import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_autofeed_campaign import render_autofeed_clip

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
CAMPAIGN45_NICK = Path("output/campaign_45/nick_eh_30")
CAMPAIGN45_NICK.mkdir(parents=True, exist_ok=True)

NICK_CLIPS = [
    {
        "slug": "nick-01-carjack-menace",
        "autofeed_slug": "autofeed-06-nick-carjack-menace",
        "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4",
        "start_s": 50.0,
        "dur_s": 16.0,
        "hook": "NICK EH 30 LOST IT IN GTA 6",
        "caption_hook": "Bro is NOT family friendly in GTA 6 😭💀",
        "yt_title": "Nick Eh 30 went full evil on NPCs in GTA 6 😭💀 #gta6 #shorts #ad",
    },
    {
        "slug": "nick-02-police-chaos",
        "autofeed_slug": "autofeed-07-nick-police-chaos",
        "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4",
        "start_s": 66.0,
        "dur_s": 16.0,
        "hook": "NICK EH 30 VS THE POLICE",
        "caption_hook": "Nick Eh 30 saying sorry while terrorizing NPCs 😭🔥",
        "yt_title": "Nick Eh 30 vs Vice City police is hilarious 😂🚨 #gta6 #shorts #ad",
    },
    {
        "slug": "nick-03-bike-bullying-npcs",
        "autofeed_slug": "autofeed-08-nick-bike-bullying-npcs",
        "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4",
        "start_s": 35.0,
        "dur_s": 16.0,
        "hook": "NICK EH 30 BULLYING NPCS",
        "caption_hook": "He really ran over NPCs and started laughing 😭💀",
        "yt_title": "Nick Eh 30 bullying NPCs on a bike in GTA 6 💀🏍️ #gta6 #shorts #ad",
    },
    {
        "slug": "nick-04-highway-menace",
        "autofeed_slug": "autofeed-09-nick-highway-menace",
        "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4",
        "start_s": 84.0,
        "dur_s": 16.0,
        "hook": "ZERO MERCY ON TRAFFIC",
        "caption_hook": "Zero mercy for Vice City traffic 💀🚨",
        "yt_title": "Nick Eh 30 lost all chill in GTA 6 🤯🔫 #gta6 #shorts #ad",
    },
    {
        "slug": "nick-05-tigers-enclosure",
        "autofeed_slug": "autofeed-10-nick-tigers-enclosure",
        "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4",
        "start_s": 104.0,
        "dur_s": 16.0,
        "hook": "THEY GOT TIGERS IN GTA 6",
        "caption_hook": "Nick Eh 30 really pulled up on tigers in GTA 6 😭🐅",
        "yt_title": "They got TIGERS in GTA 6?! Nick Eh 30 reacts 🐅💀 #gta6 #shorts #ad",
    },
]


def render_nick_split(clip: dict) -> Path | None:
    out_mp4 = CAMPAIGN45_NICK / f"{clip['slug']}.mp4"
    hook_safe = clip["hook"].replace("'", "\\'")

    # True Split Layout (zero logos):
    # Top (1080x720 @ y=80): Nick Eh 30 facecam crop=450:420:0:210 (excludes EH bar & top meter)
    # Divider (y=810): Bold yellow hook text on black pill
    # Bottom (1080x960 @ y=880): Gameplay crop=1200:960:450:110 (excludes facecam & top-right meter)
    filter_complex = (
        f"[0:v]trim=start={clip['start_s']}:duration={clip['dur_s']},setpts=PTS-STARTPTS,"
        f"scale=1920:1080,split=2[vfc][vgp];"
        f"[vfc]crop=450:420:0:210,scale=1080:720:flags=lanczos[fc];"
        f"[vgp]crop=1200:960:450:110,scale=1080:960:flags=lanczos[gp];"
        f"color=c=black:s=1080x1920:r=30[bg];"
        f"[bg][fc]overlay=0:80:shortest=1[s1];"
        f"[s1][gp]overlay=0:880:shortest=1[s2];"
        f"[s2]drawtext=text='{hook_safe}':fontfile='C\\:/Windows/Fonts/arialbd.ttf':fontsize=52:"
        f"fontcolor=yellow:box=1:boxcolor=black@0.85:boxborderw=18:x=(w-text_w)/2:y=810[v];"
        f"[0:a]atrim=start={clip['start_s']}:duration={clip['dur_s']},asetpts=PTS-STARTPTS,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )

    cmd = [
        FFMPEG, "-y",
        "-i", clip["source"],
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    print(f"Rendering split-screen {clip['slug']}...", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error {clip['slug']}:", res.stderr[-500:], flush=True)
        return None

    # Thumbnail & post kit for campaign_45/nick_eh_30
    subprocess.run([
        FFMPEG, "-y", "-ss", "4", "-i", str(out_mp4),
        "-vframes", "1", "-q:v", "2", "-update", "1", str(out_mp4.with_suffix(".jpg"))
    ], capture_output=True)

    out_mp4.with_suffix(".txt").write_text(
        f"TITLE: {clip['hook']}\nCAPTION: {clip['caption_hook']} #GTA6 #NickEh30 #Shorts\n",
        encoding="utf-8",
    )
    out_mp4.with_suffix(".json").write_text(
        json.dumps({"id": clip["slug"], "streamer": "Nick Eh 30", "hook": clip["hook"]}, indent=2),
        encoding="utf-8",
    )
    print(f"OK split-screen: {out_mp4.name}", flush=True)
    return out_mp4


def main():
    ok_split, ok_af = 0, 0
    for c in NICK_CLIPS:
        split_mp4 = render_nick_split(c)
        if not split_mp4:
            continue
        ok_split += 1
        af_ok = render_autofeed_clip({
            "slug": c["autofeed_slug"],
            "source": str(split_mp4),
            "start_s": 0.0,
            "dur_s": c["dur_s"],
            "caption_hook": c["caption_hook"],
            "yt_title": c["yt_title"],
        })
        if af_ok:
            ok_af += 1
    print(f"\nFinished: {ok_split}/5 Nick split-screens + {ok_af}/5 AutoFeed renders.")


if __name__ == "__main__":
    main()
