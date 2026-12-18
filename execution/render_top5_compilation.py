import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
TMP_DIR = Path(".tmp/yt_5shorts/countdown_badges")
TMP_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = Path("output/channel_shorts/top5/top5-gta6-countdown.mp4")

KEYWORDS = {
    1: "Beer Knockout",
    2: "Highway Smooch",
    3: "Peach Car",
    4: "Rockstar Nope",
    5: "Loony Trap",
}


def make_list_overlay(revealed_ranks: set[int], active_rank: int, stage_idx: int) -> Path:
    """
    Render progressive #1-#5 list on the left side inside safe zone (x=50, y=440).
    Compact width (~420px, < half width) and ~290px tall (~half of upper/middle area).
    """
    out_png = TMP_DIR / f"list_stage_{stage_idx}.png"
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
    # Hook-first order (<60s): #3 (Peach Car) -> #5 (Loony Trap) -> #4 (Rockstar Nope) -> #2 (Highway Smooch) -> #1 (Beer Knockout)
    clips = [
        {"rank": 3, "src": "output/channel_shorts/top5/top5-02-goronix-dream-car.mp4", "start": 0.0, "dur": 13.0},
        {"rank": 5, "src": "output/channel_shorts/top5/top5-04-looney-tunes-trap.mp4", "start": 0.0, "dur": 9.0},
        {"rank": 4, "src": "output/channel_shorts/top5/top5-05-rockstar-said-no.mp4", "start": 5.5, "dur": 11.5},
        {"rank": 2, "src": "output/channel_shorts/top5/top5-03-meanwhile-highway-chaos.mp4", "start": 0.0, "dur": 11.0},
        {"rank": 1, "src": "output/channel_shorts/top5/top5-01-beer-jewelry-robbery.mp4", "start": 11.0, "dur": 14.5},
    ]

    cmd = [FFMPEG, "-y"]
    for c in clips:
        cmd.extend(["-i", c["src"]])

    revealed = set()
    stage_pngs = []
    for i, c in enumerate(clips):
        revealed.add(c["rank"])
        stage_pngs.append(make_list_overlay(set(revealed), c["rank"], i + 1))

    for p in stage_pngs:
        cmd.extend(["-i", str(p)])

    n = len(clips)
    filters = []
    v_labels = []
    a_labels = []
    for i, c in enumerate(clips):
        b_idx = n + i
        st, dur = c["start"], c["dur"]
        filters.append(f"[{i}:v]trim=start={st}:duration={dur},setpts=PTS-STARTPTS,fps=30,setsar=1[vbase{i}]")
        # Left side inside 1:1 & cyan safe zone (x=50, y=440)
        filters.append(f"[vbase{i}][{b_idx}:v]overlay=50:440[vseg{i}]")
        filters.append(
            f"[{i}:a]atrim=start={st}:duration={dur},asetpts=PTS-STARTPTS,"
            f"aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[aseg{i}]"
        )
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

    total_dur = sum(c["dur"] for c in clips)
    print(f"Rendering Top 5 progressive list ({total_dur:.2f}s) -> {OUT_MP4}...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFMPEG ERROR:\n", res.stderr[-1500:])
        return False
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: {OUT_MP4} ({size_mb:.2f} MB)")
    return True


if __name__ == "__main__":
    main()
