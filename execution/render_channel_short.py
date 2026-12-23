import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
FFPROBE = "gta6-stream-clipper/bin/ffprobe.exe"
FX_DIR = Path("assets/channel_fx")
TMP_DIR = Path(".tmp/channel_shorts")
TMP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR = Path("output/channel_shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)

ZONE_Y = {
    "gameplay_top": 945,
    "gameplay_bottom": 945,
    "seam": 875,
    "cutaway_top": 560,
}


def _resolve_font(win_path: str, linux_fallbacks: list[str]) -> str:
    for p in [win_path, *linux_fallbacks]:
        if Path(p).exists():
            return p
    return win_path


BOLD_FONT = _resolve_font(
    r"C:\Windows\Fonts\segoeuib.ttf",
    [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
)
IMPACT_FONT = _resolve_font(
    r"C:\Windows\Fonts\impact.ttf",
    [BOLD_FONT],
)
EMOJI_FONT = _resolve_font(
    r"C:\Windows\Fonts\seguiemj.ttf",
    [
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
        BOLD_FONT,
    ],
)


def create_header_png(
    out_png: Path,
    title: str,
    red_words: list[str] | None = None,
    orange_words: list[str] | None = None,
    header_style: str = "multicolor",
    max_w: int = 960,
) -> Path:
    """
    Render top header (1080x135) on black strip inside the 4:5 & Cyan safe zone (y=285..420).
    - 'multicolor' (default): Same bold transcript font (Segoe UI Bold), red keywords + white/orange words, clean black outline.
    - 'neon': White Impact text with cyan neon outer glow.
    """
    w, h = 1080, 135
    if header_style == "neon":
        font_path = IMPACT_FONT
        fsize = 64
        scratch = Image.new("RGBA", (10, 10))
        ds = ImageDraw.Draw(scratch)
        while fsize > 34:
            font = ImageFont.truetype(font_path, fsize)
            bb = ds.textbbox((0, 0), title, font=font)
            if (bb[2] - bb[0]) <= max_w:
                break
            fsize -= 4
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx, ty = (w - tw) // 2 - bb[0], (h - th) // 2 - bb[1]
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((tx, ty), title, font=font, fill=(0, 229, 255, 255), stroke_width=8, stroke_fill=(0, 195, 255, 255))
        glow = glow.filter(ImageFilter.GaussianBlur(10))
        fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(fg).text((tx, ty), title, font=font, fill=(255, 255, 255, 255))
        Image.alpha_composite(glow, fg).save(out_png)
        return out_png

    # Multicolor transcript-matching header (supports optional '\n' for 2-line titles)
    font_path = BOLD_FONT
    red_set = {x.strip().upper() for x in (red_words or [])}
    orange_set = {x.strip().upper() for x in (orange_words or [])}
    lines = [ln.strip().split() for ln in title.strip().split("\n") if ln.strip()]

    scratch = Image.new("RGBA", (10, 10))
    ds = ImageDraw.Draw(scratch)
    fsize = 46 if len(lines) > 1 else 58
    min_fsize = 30 if len(lines) > 1 else 34
    space_w = 10 if len(lines) > 1 else 11
    line_widths = []
    while fsize > min_fsize:
        font = ImageFont.truetype(font_path, fsize)
        line_widths = []
        for words in lines:
            lw = 0
            for i, tok in enumerate(words):
                bb = ds.textbbox((0, 0), tok, font=font, stroke_width=6)
                lw += (bb[2] - bb[0]) + (space_w if i < len(words) - 1 else 0)
            line_widths.append(lw)
        if max(line_widths, default=0) <= max_w:
            break
        fsize -= 4

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    line_h = fsize + 12
    total_block_h = len(lines) * line_h
    start_y = (h - total_block_h) // 2

    for li, words in enumerate(lines):
        cur_x = (w - line_widths[li]) // 2
        row_y = start_y + li * line_h
        for tok in words:
            clean = tok.upper().strip(".,!?")
            if clean in red_set:
                fill = (255, 48, 48, 255)      # Red keyword
            elif clean in orange_set:
                fill = (255, 162, 36, 255)     # Orange accent
            else:
                fill = (255, 255, 255, 255)    # Crisp white
            bb = ds.textbbox((0, 0), tok, font=font, stroke_width=6)
            tw = bb[2] - bb[0]
            draw.text((cur_x - bb[0], row_y - bb[1]), tok, font=font, fill=fill, stroke_width=6, stroke_fill=(0, 0, 0, 255))
            cur_x += tw + space_w

    img.save(out_png)
    return out_png


def create_caption_png(
    out_png: Path,
    text: str,
    highlight_words: list[str] | None = None,
    emoji: str = "",
    font_size: int = 58,
) -> Path:
    """Render word-by-word yellow-accented caption with thick black outline and color emoji."""
    font_path = BOLD_FONT
    emoji_font_path = EMOJI_FONT
    f_text = ImageFont.truetype(font_path, font_size)
    f_emoji = ImageFont.truetype(emoji_font_path, font_size)

    hl_set = {w.strip().upper() for w in (highlight_words or [])}
    words = text.strip().split()
    scratch = Image.new("RGBA", (10, 10))
    ds = ImageDraw.Draw(scratch)

    space_w = 16
    items = []
    total_w = 0
    max_h = 0
    for idx, w_str in enumerate(words):
        bb = ds.textbbox((0, 0), w_str, font=f_text, stroke_width=7)
        ww, wh = bb[2] - bb[0], bb[3] - bb[1]
        is_hl = w_str.upper().strip(".,!?") in hl_set
        items.append(("text", w_str, is_hl, ww, wh, bb))
        total_w += ww + (space_w if idx < len(words) - 1 else 0)
        max_h = max(max_h, wh)

    if emoji:
        eb = ds.textbbox((0, 0), emoji, font=f_emoji)
        ew, eh = eb[2] - eb[0], eb[3] - eb[1]
        items.append(("emoji", emoji, False, ew, eh, eb))
        total_w += space_w + ew
        max_h = max(max_h, eh)

    canvas_w = 1080
    canvas_h = max_h + 44
    img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cur_x = (canvas_w - total_w) // 2
    for kind, token, is_hl, tw, th, bb in items:
        ty = (canvas_h - th) // 2 - bb[1]
        if kind == "text":
            fill = (255, 214, 0, 255) if is_hl else (255, 255, 255, 255)
            draw.text((cur_x - bb[0], ty + 4), token, font=f_text, fill=(0, 0, 0, 170), stroke_width=8, stroke_fill=(0, 0, 0, 170))
            draw.text((cur_x - bb[0], ty), token, font=f_text, fill=fill, stroke_width=7, stroke_fill=(0, 0, 0, 255))
        else:
            draw.text((cur_x - bb[0], ty), token, font=f_emoji, embedded_color=True)
        cur_x += tw + space_w

    img.save(out_png)
    return out_png


def build_captions_from_whisper(
    words_json_path: str,
    src_start: float,
    src_dur: float,
    out_offset: float,
    slowmo: float = 1.0,
    zone: str = "gameplay_top",
    highlight_keywords: list[str] | None = None,
    max_words_per_chunk: int = 3,
) -> list[dict]:
    """Extract only real spoken words within [src_start, src_start + src_dur] and map to output timeline."""
    data = json.loads(Path(words_json_path).read_text(encoding="utf-8"))
    src_end = src_start + src_dur
    kw_set = {k.upper() for k in (highlight_keywords or [])}

    raw_words = []
    for seg in data:
        for w in seg.get("words", []):
            if w["end"] > src_start and w["start"] < src_end:
                ws = max(w["start"], src_start) - src_start
                we = min(w["end"], src_end) - src_start
                raw_words.append({
                    "word": w["word"].strip(),
                    "start": round(out_offset + ws * slowmo, 2),
                    "end": round(out_offset + we * slowmo, 2),
                })

    captions = []
    i = 0
    while i < len(raw_words):
        chunk = raw_words[i : i + max_words_per_chunk]
        text_str = " ".join(c["word"] for c in chunk).upper()
        hl = [c["word"].strip(".,!?") for c in chunk if c["word"].upper().strip(".,!?") in kw_set]
        if not hl and chunk:
            # Highlight the punchiest/longest word in the chunk
            hl = [max(chunk, key=lambda x: len(x["word"]))["word"].strip(".,!?")]
        captions.append({
            "text": text_str,
            "highlight": hl,
            "emoji": "",
            "start_s": chunk[0]["start"],
            "end_s": max(chunk[-1]["end"], chunk[0]["start"] + 0.35),
            "zone": zone,
        })
        i += max_words_per_chunk

    # Strictly prevent any two captions from overlapping in time
    cleaned = []
    for idx, cap in enumerate(captions):
        if idx + 1 < len(captions):
            cap["end_s"] = round(min(cap["end_s"], captions[idx + 1]["start_s"] - 0.03), 2)
        if cap["end_s"] - cap["start_s"] >= 0.12:
            cleaned.append(cap)
    return cleaned


def render_channel_short(
    slug: str,
    header_title: str,
    segments: list[dict],
    captions: list[dict],
    fc_crop: str = "crop=560:355:0:275",
    gp_crop: str = "crop=1200:960:450:110",
    header_appear_s: float = 0.0,
    header_style: str = "multicolor",
    red_words: list[str] | None = None,
    orange_words: list[str] | None = None,
    use_lightning: bool = False,
) -> bool:
    """
    Build a fluent channel Short:
      - Unstretched natural aspect ratio on both facecam and gameplay
      - Multicolor top header (red keywords + white/orange words) or optional neon glow
      - Whisper-matched 3-zone shifting captions (only when speech occurs)
      - Optional CJ cutaway before action + B&W slow-mo tension blocks
    """
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    header_png = TMP_DIR / f"{slug}_header.png"
    create_header_png(header_png, header_title, red_words=red_words, orange_words=orange_words, header_style=header_style)

    cap_pngs = []
    for i, c in enumerate(captions):
        p = TMP_DIR / f"{slug}_cap_{i:02d}.png"
        create_caption_png(p, c["text"], c.get("highlight", []), c.get("emoji", ""))
        cap_pngs.append((p, c))

    unique_srcs = []
    for seg in segments:
        if seg["source"] not in unique_srcs:
            unique_srcs.append(seg["source"])

    cmd = [FFMPEG, "-y"]
    for us in unique_srcs:
        cmd.extend(["-i", us])

    header_idx = len(unique_srcs)
    lightning_idx = header_idx + 1
    zap_idx = header_idx + 2
    bass_idx = header_idx + 3
    cap_start_idx = header_idx + 4

    cmd.extend([
        "-i", str(header_png),
        "-i", str(FX_DIR / "lightning_fx.mov"),
        "-i", str(FX_DIR / "zap_sfx.wav"),
        "-i", str(FX_DIR / "bass_drop.wav"),
    ])
    for p, _ in cap_pngs:
        cmd.extend(["-i", str(p)])

    filters = []
    v_seg_labels = []
    a_seg_labels = []
    cur_t = 0.0
    bw_start_t = None

    for idx, seg in enumerate(segments):
        s_idx = unique_srcs.index(seg["source"])
        st = seg["start_s"]
        dur = seg["dur_s"]
        slow = float(seg.get("slowmo", 1.0))
        out_dur = round(dur * slow, 3)

        if seg["type"] == "split":
            if seg.get("bw") and bw_start_t is None:
                bw_start_t = cur_t

            src_scale = seg.get("src_scale", "1920:1080")
            seg_fc = seg.get("fc_crop", fc_crop)
            seg_gp = seg.get("gp_crop", gp_crop)
            bw_filter = ",hue=s=0,eq=contrast=1.22:brightness=-0.03" if seg.get("bw") else ""
            filters.append(
                f"[{s_idx}:v]trim=start={st}:duration={dur},setpts={slow}*(PTS-STARTPTS),"
                f"fps=30,scale={src_scale}{bw_filter},split=3[sfc{idx}][sgp{idx}][sbl{idx}]"
            )
            # Instagram 4:5 / 1:1 / Safe-Zone framing:
            # y=0..285 black void | y=285..420 header | y=420..920 facecam (1080x500) | y=920..1635 gameplay (1080x715) | y=1635..1920 blur
            filters.append(f"[sfc{idx}]{seg_fc},scale=1080:500:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:500[fc{idx}]")
            filters.append(f"[sgp{idx}]{seg_gp},scale=1080:715:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:715[gp{idx}]")
            filters.append(
                f"[sbl{idx}]{seg_gp},scale=1080:400:force_original_aspect_ratio=increase,"
                f"crop=1080:285,boxblur=28:5,colorchannelmixer=rr=0.55:gg=0.55:bb=0.55[bl{idx}]"
            )
            filters.append(f"color=c=black:s=1080x1920:r=30:d={out_dur}[canv{idx}]")
            filters.append(f"[canv{idx}][fc{idx}]overlay=0:420:shortest=1[x1_{idx}]")
            filters.append(f"[x1_{idx}][gp{idx}]overlay=0:920:shortest=1[x2_{idx}]")
            filters.append(f"[x2_{idx}][bl{idx}]overlay=0:1635:shortest=1,setsar=1[vseg{idx}]")

            atempo_chain = f",atempo={round(1.0 / slow, 4)}" if slow > 1.0 else ""
            filters.append(
                f"[{s_idx}:a]atrim=start={st}:duration={dur},asetpts=PTS-STARTPTS"
                f"{atempo_chain},aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[aseg{idx}]"
            )

        elif seg["type"] == "gameplay":
            src_scale = seg.get("src_scale", "1080:1920")
            seg_gp = seg.get("gp_crop", "crop=1080:1215:0:420")
            bw_filter = ",hue=s=0,eq=contrast=1.22:brightness=-0.03" if seg.get("bw") else ""
            filters.append(
                f"[{s_idx}:v]trim=start={st}:duration={dur},setpts={slow}*(PTS-STARTPTS),"
                f"fps=30,scale={src_scale}{bw_filter},split=2[sgp{idx}][sbl{idx}]"
            )
            filters.append(f"[sgp{idx}]{seg_gp},scale=1080:1215:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1215[gp{idx}]")
            filters.append(
                f"[sbl{idx}]{seg_gp},scale=1080:400:force_original_aspect_ratio=increase,"
                f"crop=1080:285,boxblur=28:5,colorchannelmixer=rr=0.55:gg=0.55:bb=0.55[bl{idx}]"
            )
            filters.append(f"color=c=black:s=1080x1920:r=30:d={out_dur}[canv{idx}]")
            filters.append(f"[canv{idx}][gp{idx}]overlay=0:420:shortest=1[x1_{idx}]")
            filters.append(f"[x1_{idx}][bl{idx}]overlay=0:1635:shortest=1,setsar=1[vseg{idx}]")

            atempo_chain = f",atempo={round(1.0 / slow, 4)}" if slow > 1.0 else ""
            filters.append(
                f"[{s_idx}:a]atrim=start={st}:duration={dur},asetpts=PTS-STARTPTS"
                f"{atempo_chain},aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[aseg{idx}]"
            )

        elif seg["type"] == "cutaway":
            filters.append(
                f"[{s_idx}:v]trim=start={st}:duration={dur},setpts=PTS-STARTPTS,fps=30,split=2[cfg{idx}][cbg{idx}]"
            )
            filters.append(
                f"[cbg{idx}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                f"boxblur=28:5,colorchannelmixer=rr=0.45:gg=0.45:bb=0.45[cbg_out{idx}]"
            )
            filters.append(f"[cfg{idx}]scale=1080:608:force_original_aspect_ratio=increase,crop=1080:608[cfg_out{idx}]")
            filters.append(f"[cbg_out{idx}][cfg_out{idx}]overlay=0:656:shortest=1,setsar=1[vseg{idx}]")
            filters.append(
                f"[{s_idx}:a]atrim=start={st}:duration={dur},asetpts=PTS-STARTPTS,"
                f"aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo,volume=1.35[aseg{idx}]"
            )

        v_seg_labels.append(f"[vseg{idx}]")
        a_seg_labels.append(f"[aseg{idx}]")
        cur_t = round(cur_t + out_dur, 3)

    total_dur = cur_t
    filters.append(f"{''.join(v_seg_labels)}concat=n={len(v_seg_labels)}:v=1:a=0[v_concat]")
    filters.append(f"{''.join(a_seg_labels)}concat=n={len(a_seg_labels)}:v=0:a=1[a_concat]")

    filters.append(f"[v_concat][{header_idx}:v]overlay=0:285:enable='gte(t,{header_appear_s})'[v_hdr]")
    last_v = "v_hdr"
    if use_lightning:
        filters.append(
            f"[{lightning_idx}:v]setpts=PTS+{header_appear_s}/TB[lfx];"
            f"[v_hdr][lfx]overlay=0:0:eof_action=pass:enable='between(t,{header_appear_s},{header_appear_s + 0.4})'[v_lfx]"
        )
        last_v = "v_lfx"

    for idx, (_, cap) in enumerate(cap_pngs):
        c_idx = cap_start_idx + idx
        y_pos = ZONE_Y.get(cap.get("zone", "gameplay_top"), 775)
        nxt = f"v_cap_{idx}"
        filters.append(f"[{last_v}][{c_idx}:v]overlay=0:{y_pos}:enable='between(t,{cap['start_s']},{cap['end_s']})'[{nxt}]")
        last_v = nxt

    filters.append(f"[{last_v}]copy[vout]")

    mix_inputs = ["[a_concat]"]
    if use_lightning:
        zap_ms = int(header_appear_s * 1000)
        filters.append(f"[{zap_idx}:a]adelay={zap_ms}|{zap_ms},volume=0.55[azap]")
        mix_inputs.append("[azap]")
    if bw_start_t is not None:
        bass_ms = int(bw_start_t * 1000)
        filters.append(f"[{bass_idx}:a]adelay={bass_ms}|{bass_ms},volume=0.7[abass]")
        mix_inputs.append("[abass]")

    fade_st = round(max(0.0, total_dur - 1.0), 3)
    if len(mix_inputs) > 1:
        filters.append(
            f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0,"
            f"afade=t=out:st={fade_st}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )
    else:
        filters.append(f"[a_concat]afade=t=out:st={fade_st}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(out_mp4),
    ])

    print(f"Rendering upgraded channel Short: {out_mp4.name} (total={total_dur:.2f}s)...", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        err_lines = [l for l in res.stderr.splitlines() if "Error" in l or "Invalid" in l or "No such" in l]
        print("FFmpeg error:", "\n".join(err_lines) or res.stderr[-1000:], flush=True)
        return False

    print(f"SUCCESS: {out_mp4} ({out_mp4.stat().st_size / (1024*1024):.2f} MB)", flush=True)
    subprocess.run([
        FFMPEG, "-y", "-ss", "3.0", "-i", str(out_mp4),
        "-vframes", "1", "-q:v", "2", "-update", "1", str(out_mp4.with_suffix(".jpg"))
    ], capture_output=True)
    return True
