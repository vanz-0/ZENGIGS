import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import render_channel_short as rcs
from render_channel_short import build_captions_from_whisper, render_channel_short

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
NORM_DIR = Path(".tmp/yt_5shorts_b2/norm")
NORM_DIR.mkdir(parents=True, exist_ok=True)
BADGE_DIR = Path(".tmp/yt_5shorts_b2/badges")
BADGE_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR = Path("output/channel_shorts/top5_b2")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = OUT_DIR / "top5-b2-gta6-countdown.mp4"

rcs.OUT_DIR = NORM_DIR

KEYWORDS = {
    1: "Beach Fight",
    2: "Bathtub Gas",
    3: "Hostile NPC",
    4: "Robbery Fail",
    5: "Unlucky Timing",
}


def make_list_overlay(revealed_ranks: set[int], active_rank: int, stage_idx: int) -> Path:
    out_png = BADGE_DIR / f"list_stage_{stage_idx}.png"
    w, h = 440, 290
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)

    row_h = 54
    for r in range(1, 6):
        y = (r - 1) * row_h + 6
        if r in revealed_ranks:
            text = f"#{r}  {KEYWORDS[r]}"
            fill = (255, 214, 0, 255) if r == active_rank else (255, 255, 255, 255)
        else:
            text = f"#{r}"
            fill = (230, 230, 230, 210)
        draw.text((8, y + 2), text, font=font, fill=(0, 0, 0, 180), stroke_width=6, stroke_fill=(0, 0, 0, 180))
        draw.text((8, y), text, font=font, fill=fill, stroke_width=5, stroke_fill=(0, 0, 0, 255))

    img.save(out_png)
    return out_png


def main():
    jobs = [
        {
            "rank": 3,
            "slug": "b2-03-hostile-npc",
            "header_title": "Why So HOSTILE in GTA6",
            "red_words": ["HOSTILE"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts_b2/short_3_UyfbFrt8rLU.mp4",
                "src_scale": "1080:1920",
                "gp_crop": "crop=1080:940:0:640",
                "start_s": 0.0,
                "dur_s": 11.5,
            }],
            "captions": build_captions_from_whisper(
                ".tmp/yt_5shorts_b2/short_3_UyfbFrt8rLU_words.json",
                src_start=0.0, src_dur=11.5, out_offset=0.0,
                zone="gameplay_top", highlight_keywords=["CHILL", "STRIKES", "LUCKY"]
            ),
        },
        {
            "rank": 5,
            "slug": "b2-05-unlucky-timing",
            "header_title": "UNLUCKIEST Timing in GTA6",
            "red_words": ["UNLUCKIEST"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts_b2/short_1_FCV5yZyT3tA.mp4",
                "src_scale": "720:1280",
                "gp_crop": "crop=720:760:0:320",
                "start_s": 0.0,
                "dur_s": 10.5,
            }],
            "captions": [],
        },
        {
            "rank": 4,
            "slug": "b2-04-robbery-fail",
            "header_title": "Robbery Gone WRONG in GTA6",
            "red_words": ["WRONG"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts_b2/short_4_Db6ELcNwBtE.mp4",
                "src_scale": "1080:1920",
                "gp_crop": "crop=1080:720:0:660",
                "start_s": 0.0,
                "dur_s": 12.0,
            }],
            "captions": [],
        },
        {
            "rank": 2,
            "slug": "b2-02-bathtub-gas",
            "header_title": "Gas In A BATHTUB in GTA6",
            "red_words": ["BATHTUB"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts_b2/short_5_MZjR3inQhps.mp4",
                "src_scale": "1080:1920",
                "gp_crop": "crop=1080:940:0:460",
                "start_s": 0.0,
                "dur_s": 14.0,
            }],
            "captions": [],
        },
        {
            "rank": 1,
            "slug": "b2-01-beach-fight",
            "header_title": "He Fought The WHOLE BEACH",
            "red_words": ["WHOLE", "BEACH"],
            "orange_words": [],
            "segments": [{
                "type": "split",
                "source": ".tmp/yt_5shorts_b2/short_2_Ev9grXEOutE.mp4",
                "src_scale": "1080:1920",
                "fc_crop": "crop=1080:580:0:0",
                "gp_crop": "crop=1080:980:0:740",
                "start_s": 0.0,
                "dur_s": 15.0,
            }],
            "captions": build_captions_from_whisper(
                ".tmp/yt_5shorts_b2/short_2_Ev9grXEOutE_words.json",
                src_start=0.0, src_dur=15.0, out_offset=0.0,
                zone="gameplay_top", highlight_keywords=["START", "KNOCKING", "MINUTE"]
            ),
        },
    ]

    for j in jobs:
        ok = render_channel_short(
            slug=j["slug"],
            header_title=j["header_title"],
            red_words=j["red_words"],
            orange_words=j["orange_words"],
            segments=j["segments"],
            captions=j["captions"],
        )
        if not ok:
            raise RuntimeError(f"Failed rendering {j['slug']}")

    cmd = [FFMPEG, "-y"]
    for j in jobs:
        cmd.extend(["-i", str(NORM_DIR / f"{j['slug']}.mp4")])

    revealed = set()
    stage_pngs = []
    for i, j in enumerate(jobs):
        revealed.add(j["rank"])
        stage_pngs.append(make_list_overlay(set(revealed), j["rank"], i + 1))

    for p in stage_pngs:
        cmd.extend(["-i", str(p)])

    n = len(jobs)
    filters = []
    v_labels = []
    a_labels = []
    for i, j in enumerate(jobs):
        b_idx = n + i
        filters.append(f"[{i}:v]fps=30,setsar=1[vbase{i}]")
        filters.append(f"[vbase{i}][{b_idx}:v]overlay=50:440[vseg{i}]")
        filters.append(f"[{i}:a]aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[aseg{i}]")
        v_labels.append(f"[vseg{i}]")
        a_labels.append(f"[aseg{i}]")

    filters.append(f"{''.join(v_labels)}concat=n={n}:v=1:a=0[vout]")
    filters.append(f"{''.join(a_labels)}concat=n={n}:v=0:a=1[aout]")

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        str(OUT_MP4),
    ])

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFMPEG ERROR:\n", res.stderr[-1500:])
        return
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
