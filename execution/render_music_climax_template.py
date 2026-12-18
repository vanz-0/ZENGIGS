import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
FFPROBE = "gta6-stream-clipper/bin/ffprobe.exe"
AUDIO_MASTER = "assets/music_promo/things_i_couldve_said_2m34s.wav"
TMP_DIR = Path(".tmp/music_promo")
TMP_DIR.mkdir(parents=True, exist_ok=True)


def create_text_pill_png(
    out_png: Path,
    text: str = "Game of the Year!!",
    emojis: str = "💀🤯",
    font_size: int = 50,
    emoji_size: int = 54,
) -> Path:
    """Create a crisp TikTok-style black-on-white rounded pill with full-color emojis and soft shadow."""
    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    emoji_font_path = r"C:\Windows\Fonts\seguiemj.ttf"

    f_text = ImageFont.truetype(font_path, font_size)
    f_emoji = ImageFont.truetype(emoji_font_path, emoji_size)

    # Measure on scratch image
    scratch = Image.new("RGBA", (10, 10))
    d_scratch = ImageDraw.Draw(scratch)
    tb = d_scratch.textbbox((0, 0), text, font=f_text)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]

    eb = d_scratch.textbbox((0, 0), emojis, font=f_emoji)
    ew, eh = eb[2] - eb[0], eb[3] - eb[1]

    gap = 18
    pad_x = 38
    pad_y = 22
    pill_w = tw + gap + ew + pad_x * 2
    pill_h = max(th, eh) + pad_y * 2

    margin = 20
    canvas_w = pill_w + margin * 2
    canvas_h = pill_h + margin * 2

    # Soft shadow layer
    shadow = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    ds.rounded_rectangle(
        [margin, margin + 4, margin + pill_w, margin + pill_h + 4],
        radius=24,
        fill=(0, 0, 0, 110),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))

    # White pill foreground
    pill = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle(
        [margin, margin, margin + pill_w, margin + pill_h],
        radius=24,
        fill=(255, 255, 255, 255),
    )

    text_x = margin + pad_x - tb[0]
    text_y = margin + (pill_h - th) // 2 - tb[1] - 2
    dp.text((text_x, text_y), text, font=f_text, fill=(0, 0, 0, 255))

    emoji_x = margin + pad_x + tw + gap - eb[0]
    emoji_y = margin + (pill_h - eh) // 2 - eb[1]
    dp.text((emoji_x, emoji_y), emojis, font=f_emoji, embedded_color=True)

    combined = Image.alpha_composite(shadow, pill)
    combined.save(out_png)
    return out_png


def render_climax_square_edit(
    part1_src: str,
    part1_start: float,
    part1_end: float,
    part2_src: str,
    part2_start: float,
    beat_time: float,
    climax_src_len: float,
    slowmo_factor: float,
    out_mp4: Path,
    pill_text: str = "Game of the Year!!",
    pill_emojis: str = "💀🤯",
    overlay_appear_at: float | None = None,
) -> bool:
    """Render the challenge template: square center + blurred bars + dark snap + B&W slow-mo + top white pill."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    pill_png = TMP_DIR / f"{out_mp4.stem}_pill.png"
    create_text_pill_png(pill_png, text=pill_text, emojis=pill_emojis)

    p1_dur = round(part1_end - part1_start, 3)
    p2_dur = round(beat_time - p1_dur, 3)
    p2_end = round(part2_start + p2_dur, 3)
    p3_start = p2_end
    p3_end = round(p3_start + climax_src_len, 3)
    p3_out_dur = round(climax_src_len * slowmo_factor, 3)
    total_dur = round(p1_dur + p2_dur + p3_out_dur, 3)

    if overlay_appear_at is None:
        overlay_appear_at = beat_time

    # Snap transition duration (quick 0.08s dark snap right on the beat)
    snap_d = 0.08
    p2_fade_out_st = round(max(0.0, p2_dur - snap_d), 3)
    audio_fade_st = round(max(0.0, total_dur - 1.5), 3)

    # Top of 1040x1040 square in 1080x1920 is y=440.
    # Place white pill slightly higher than square top edge: y=305 (pill spans ~325..420)
    filter_complex = (
        f"[0:v]trim=start={part1_start}:end={part1_end},setpts=PTS-STARTPTS[p1];"
        f"[1:v]trim=start={part2_start}:end={p2_end},setpts=PTS-STARTPTS,"
        f"fade=type=out:start_time={p2_fade_out_st}:duration={snap_d}:color=black[p2];"
        f"[1:v]trim=start={p3_start}:end={p3_end},setpts={slowmo_factor}*(PTS-STARTPTS),"
        f"hue=s=0,eq=contrast=1.35:brightness=-0.04,"
        f"fade=type=in:start_time=0:duration={snap_d}:color=black[p3];"
        f"[p1][p2][p3]concat=n=3:v=1:a=0[v_raw];"
        f"[v_raw]split=2[fg_raw][bg_raw];"
        f"[bg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=28:5,colorchannelmixer=rr=0.35:gg=0.35:bb=0.35[bg];"
        f"[fg_raw]scale=1040:1040:force_original_aspect_ratio=increase,crop=1040:1040[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2[base];"
        f"[base][3:v]overlay=(W-w)/2:305:enable='gte(t,{overlay_appear_at})'[v];"
        f"[2:a]atrim=0:{total_dur},afade=t=out:st={audio_fade_st}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )

    cmd = [
        FFMPEG, "-y",
        "-i", part1_src,
        "-i", part2_src,
        "-i", AUDIO_MASTER,
        "-i", str(pill_png),
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(
        f"Rendering {out_mp4.name}: "
        f"p1=[{part1_start}..{part1_end}] ({p1_dur}s), "
        f"p2=[{part2_start}..{p2_end}] ({p2_dur}s) -> snap dark @ {beat_time}s -> "
        f"p3=[{p3_start}..{p3_end}] x{slowmo_factor} ({p3_out_dur}s) | total={total_dur}s"
    )
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg error:", res.stderr[-800:])
        return False

    print(f"SUCCESS: {out_mp4} ({out_mp4.stat().st_size / (1024*1024):.2f} MB)")

    # Extract climax thumbnail (e.g. 20.5s during slow-mo with pill visible)
    thumb_jpg = out_mp4.with_suffix(".jpg")
    subprocess.run([
        FFMPEG, "-y", "-ss", str(beat_time + 1.5), "-i", str(out_mp4),
        "-vframes", "1", "-q:v", "2", "-update", "1", str(thumb_jpg)
    ], capture_output=True)

    # Update metadata json
    meta = {
        "id": out_mp4.stem,
        "title": "VICE CITY CLIMAX (19S BEAT DROP EDIT - CHALLENGE TEMPLATE)",
        "duration_seconds": total_dur,
        "template_spec": {
            "part1_source": part1_src,
            "part1_range_s": [part1_start, part1_end],
            "part1_end_note": "Lengthened slightly to 14.55s so Lucia/Jason entrance snaps cleanly right as screen turns dark",
            "part2_source": part2_src,
            "part2_range_s": [part2_start, p2_end],
            "beat_drop_s": beat_time,
            "climax_transition": "0.08s dark snap into high-contrast B&W + 1.6x slow-mo right as girl enters frame",
            "climax_source_range_s": [p3_start, p3_end],
            "slowmo_factor": slowmo_factor,
            "top_overlay_text": f"{pill_text} {pill_emojis}",
            "top_overlay_style": "Black text on white rounded pill with color emojis at y=305 (slightly above 1040x1040 square)",
            "top_overlay_appear_s": overlay_appear_at,
            "audio": "Things I Could've Said (Mahaji, Xaiah & Ominousyl) @ 2:34 mark",
        },
        "sound_urls": {
            "instagram": "https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==",
            "tiktok": "https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/",
            "youtube_shorts": "https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP",
        },
    }
    out_mp4.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="output/campaign_music_promo/things-custom-19s-climax-square.mp4")
    args = parser.parse_args()

    render_climax_square_edit(
        part1_src="output/campaign_music_promo/things-10-overseas-highway-horizon.mp4",
        part1_start=0.0,
        part1_end=14.55,
        part2_src="output/campaign_music_promo/things-07-rooftop-skyline-view.mp4",
        part2_start=3.0,
        beat_time=19.0,
        climax_src_len=5.0,
        slowmo_factor=1.6,
        out_mp4=Path(args.out),
        pill_text="Game of the Year!!",
        pill_emojis="💀🤯",
        overlay_appear_at=19.0,
    )


if __name__ == "__main__":
    main()
