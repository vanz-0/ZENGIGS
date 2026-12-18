import argparse
import json
import subprocess
from pathlib import Path

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
FFPROBE = "gta6-stream-clipper/bin/ffprobe.exe"

WATERMARK_PNG = Path("assets/autofeed/watermarks/wm_1_15-12-17.png")
DEMO_ENDCARD = Path("assets/autofeed/AutoFeed_Product_Demo_&_Branding.mp4")
OUT_DIR = Path("output/campaign_autofeed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Default curated Section A sources from clean zero-logo campaign_45 renders
DEFAULT_CLIPS = [
    {
        "slug": "autofeed-01-jynxzi-holy-slop",
        "source": "output/campaign_45/jynxzi/jynxzi-01-holy-slop.mp4",
        "start_s": 0.0,
        "dur_s": 16.0,
        "caption_hook": "Bro could NOT believe what just happened in GTA 6 😂🔥",
        "yt_title": "Jynxzi loses it playing GTA 6 😂🔥 #gta6 #shorts #ad",
    },
    {
        "slug": "autofeed-02-kai-how-much-money",
        "source": "output/campaign_45/kai_cenat/kai-04-how-much-money.mp4",
        "start_s": 0.0,
        "dur_s": 16.0,
        "caption_hook": "Kai Cenat reaction to GTA 6 is unreal 😭💀",
        "yt_title": "Kai Cenat shocked by GTA 6 gameplay 😭💀 #gta6 #shorts #ad",
    },
    {
        "slug": "autofeed-03-jynxzi-run-for-your-life",
        "source": "output/campaign_45/jynxzi/jynxzi-02-run-for-your-life.mp4",
        "start_s": 0.0,
        "dur_s": 16.0,
        "caption_hook": "GTA 6 chases get intense real quick 😭🚨",
        "yt_title": "GTA 6 chase had Jynxzi panicking 🚨😂 #gta6 #shorts #ad",
    },
    {
        "slug": "autofeed-04-jynxzi-miami-night-crash",
        "source": "output/campaign_45/jynxzi/jynxzi-06-miami-night-crash.mp4",
        "start_s": 0.0,
        "dur_s": 16.0,
        "caption_hook": "Vice City night driving physics in GTA 6 🤯🚗",
        "yt_title": "GTA 6 night crash physics look insane 🤯 #gta6 #shorts #ad",
    },
    {
        "slug": "autofeed-05-jynxzi-jason-bleeding-panic",
        "source": "output/campaign_45/jynxzi/jynxzi-09-jason-bleeding-panic.mp4",
        "start_s": 0.0,
        "dur_s": 16.0,
        "caption_hook": "Jason barely survived this in GTA 6 💀🚨",
        "yt_title": "Jynxzi panicking as Jason in GTA 6 💀 #gta6 #shorts #ad",
    },
]


def probe_duration(path: Path) -> float:
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True
    )
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 0.0


def render_autofeed_clip(clip: dict) -> bool:
    slug = clip["slug"]
    src = Path(clip["source"])
    if not src.exists():
        print(f"Skipping missing source: {src}")
        return False

    out_mp4 = OUT_DIR / f"{slug}.mp4"
    src_dur = probe_duration(src)
    sec_a_dur = min(float(clip.get("dur_s", 16.0)), max(8.0, src_dur - float(clip.get("start_s", 0.0))))
    sec_a_start = float(clip.get("start_s", 0.0))

    # Section A: 1080x1920 30fps + Official AutoFeed watermark (380px wide, aspect-ratio preserved) at y=1575 (bottom clean zone)
    # Section B: Full unmodified AutoFeed_Product_Demo_&_Branding.mp4 scaled cleanly from 720x1280 -> 1080x1920 30fps
    filter_complex = (
        f"[0:v]trim=start={sec_a_start}:duration={sec_a_dur},setpts=PTS-STARTPTS,"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[va_base];"
        f"[2:v]scale=380:-1[wm];"
        f"[va_base][wm]overlay=(W-w)/2:1575[va];"
        f"[0:a]atrim=start={sec_a_start}:duration={sec_a_dur},asetpts=PTS-STARTPTS,"
        f"aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[aa];"
        f"[1:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30[vb];"
        f"[1:a]aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[ab];"
        f"[va][aa][vb][ab]concat=n=2:v=1:a=1[v][a]"
    )

    cmd = [
        FFMPEG, "-y",
        "-i", str(src),
        "-i", str(DEMO_ENDCARD),
        "-i", str(WATERMARK_PNG),
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"Rendering {slug} (Section A={sec_a_dur:.2f}s + Official Demo End-Card)...", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FFmpeg error for {slug}: {res.stderr[-600:]}")
        return False

    total_dur = probe_duration(out_mp4)
    print(f"SUCCESS: {out_mp4.name} ({total_dur:.2f}s, {out_mp4.stat().st_size / (1024*1024):.2f} MB)", flush=True)

    # Thumbnail at 4s (Section A showing GTA 6 + AutoFeed watermark)
    thumb_jpg = out_mp4.with_suffix(".jpg")
    subprocess.run([
        FFMPEG, "-y", "-ss", "4", "-i", str(out_mp4),
        "-vframes", "1", "-q:v", "2", "-update", "1", str(thumb_jpg)
    ], capture_output=True)

    # Post kit with MANDATORY autofeed.ai + #ad + bio reminder
    txt_content = (
        f"CAMPAIGN: AutoFeed × GTA 6 – Faceless Content Automation Campaign\n"
        f"YOUTUBE SHORTS TITLE: {clip['yt_title']}\n\n"
        f"POST CAPTION (Mandatory 'autofeed.ai' + '#ad' included):\n"
        f"{clip['caption_hook']}\n"
        f"Made with autofeed.ai #ad\n\n"
        f"BIO REQUIREMENT CHECK:\n"
        f"- Profile Bio URL must be exact: https://www.autofeed.ai/\n"
        f"- Official Discord: https://discord.gg/TbgcV567U\n\n"
        f"HASHTAGS:\n"
        f"#GTA6 #GTAVI #AutoFeed #ad #Gaming #Shorts #Viral #ViceCity\n"
    )
    out_mp4.with_suffix(".txt").write_text(txt_content, encoding="utf-8")

    meta = {
        "id": slug,
        "campaign": "AutoFeed x GTA 6",
        "source_clip": str(src),
        "section_a_duration_s": round(sec_a_dur, 2),
        "section_b_endcard": str(DEMO_ENDCARD),
        "watermark_used": str(WATERMARK_PNG),
        "total_duration_s": round(total_dur, 2),
        "mandatory_bio_url": "https://www.autofeed.ai/",
        "mandatory_caption_tokens": ["autofeed.ai", "#ad"],
    }
    out_mp4.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    clips = DEFAULT_CLIPS[:args.limit]
    ok = 0
    for c in clips:
        if render_autofeed_clip(c):
            ok += 1
    print(f"\nFinished {ok}/{len(clips)} AutoFeed campaign videos.")


if __name__ == "__main__":
    main()
