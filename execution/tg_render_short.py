"""
execution/tg_render_short.py
Renders a 1080x1920 vertical Short from walkthrough_sample.webm
using the gta6-clipper heuristics:
  - Full-frame gameplay padded top/bottom with blurred fill
  - Karaoke word-by-word captions (yellow active, white inactive, 7px black stroke)
  - White rounded hook badge at seam
  - loudnorm audio
  - Output: NicheMachine/shorts/<date>/
Usage:
  python execution/tg_render_short.py
"""

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

# ─── SWEAR FILTER ─────────────────────────────────────────────────────────────
# Censors profanity in captions/post text. Keeps first+last letter, fills middle
# with *. Add words freely — matching is case-insensitive, whole-word.
SWEAR_LIST = [
    "fuck", "fucking", "fucked", "fucker", "fucks", "fuckin",
    "shit", "shits", "shitting", "shitty",
    "bitch", "bitches", "bitching",
    "ass", "asshole", "assholes",
    "damn", "damned",
    "crap",
    "piss", "pissed",
    "bastard", "bastards",
    "cunt", "cunts",
    "dick", "dicks",
    "cock", "cocks",
    "pussy",
    "whore", "whores",
    "nigga", "niggas",
    "hell",
]

def _censor(word: str) -> str:
    """'fucking' → 'f*****g', single-char words left as-is."""
    if len(word) <= 2:
        return word[0] + "*"
    return word[0] + "*" * (len(word) - 2) + word[-1]

_SWEAR_RE = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in sorted(SWEAR_LIST, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)

def clean(text: str) -> str:
    """Replace every swear word in text with a censored version."""
    def _replace(m):
        return _censor(m.group(0))
    return _SWEAR_RE.sub(_replace, text)

# ─── PATHS ────────────────────────────────────────────────────────────────────
ROOT      = Path(__file__).resolve().parent.parent
BIN       = ROOT / ".agents" / "skills" / "niche-machine" / "bin"
FFMPEG    = BIN / "ffmpeg.exe"
FFPROBE   = BIN / "ffprobe.exe"
WHISPER   = BIN / "whisper-cli.exe"
MODEL_DIR = ROOT / ".niche-machine" / "models"
WHISPER_M = MODEL_DIR / "ggml-small.en.bin"
SRC       = ROOT / "NicheMachine" / "gameplay" / "walkthrough_sample.webm"  # default, overridden below
OUT_DIR   = ROOT / "NicheMachine" / "shorts" / str(date.today())
WORK      = ROOT / ".tmp" / "tg_short_work"

# ─── CLIP WINDOW (seconds into SRC) ───────────────────────────────────────────
# Update these lines for each new clip, everything else is automatic
SRC       = ROOT / "NicheMachine" / "gameplay" / "tg_part2.webm"
CLIP_SS   = 80.0    # Typical Gamer reacts: "Wait is this when we get to start to play... this is looking so good"
CLIP_DUR  = 31.0

HOOK_RAW  = "TYPICAL GAMER SEES GTA 6 GRAPHICS 🤯"
SLUG      = "tg-reacts-gta6-graphics"
TAGS      = "#GTA6 #GTAVI #typicalgamer #gaming #gta6reaction #gta6gameplay"
CAPTION   = "Typical Gamer's reaction seeing GTA 6 gameplay and graphics for the first time 😭 'This is looking so good!'"

# auto-censor hook for display
HOOK = clean(HOOK_RAW)

# ─── HELPERS ──────────────────────────────────────────────────────────────────
def run(cmd, **kw):
    cmd = [str(c) for c in cmd]
    print("▶", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("STDERR:", r.stderr[-800:])
    return r

def font(size):
    from PIL import ImageFont
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/Impact.ttf",
        "C:/Windows/Fonts/verdana.ttf",
    ]
    for f in candidates:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])

# ─── STEP 1: Extract audio slice ──────────────────────────────────────────────
def extract_audio(src, ss, dur, out_wav):
    run([FFMPEG, "-y", "-loglevel", "error",
         "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
         "-ac", "1", "-ar", "16000", str(out_wav)])

# ─── STEP 2: Whisper transcription ────────────────────────────────────────────
def transcribe(wav, out_base):
    r = run([WHISPER, "-m", str(WHISPER_M), "-f", str(wav),
             "-ojf", "-of", str(out_base), "-ng", "-ml", "1"])
    jpath = Path(str(out_base) + ".json")
    if not jpath.exists():
        raise RuntimeError("Whisper did not produce JSON: " + r.stderr[-300:])
    with open(jpath, encoding="utf-8") as f:
        data = json.load(f)
    segs = data.get("transcription", [])
    words = []
    for s in segs:
        t = s.get("text", "").strip()
        if not t or re.fullmatch(r"\[.*\]|\(.*\)", t):
            continue
        if re.fullmatch(r"[^\w]+", t) and words:
            words[-1]["t"] += t
            continue
        offsets = s.get("offsets", {})
        words.append({
            "t": t,
            "s": offsets.get("from", 0) / 1000.0,
            "e": offsets.get("to", 0) / 1000.0,
        })
    return words

# ─── STEP 3: Caption frames (gta6clip style) ──────────────────────────────────
def caption_frames(words, hook, seam_y, cap_y, dur, outdir):
    from PIL import Image, ImageDraw
    outdir.mkdir(exist_ok=True)
    hf  = font(50)
    cf_ = font(84)

    def base():
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        d  = ImageDraw.Draw(im)
        if hook:
            lines = wrap(d, hook.upper(), hf, 900)[:3]
            lh = 62
            bh = lh * len(lines) + 34
            top = seam_y - bh // 2
            bw  = max(d.textlength(l, font=hf) for l in lines) + 60
            d.rounded_rectangle(
                [540 - bw / 2, top, 540 + bw / 2, top + bh],
                18, fill=(255, 255, 255, 255)
            )
            for i, l in enumerate(lines):
                d.text(
                    (540, top + 17 + i * lh + lh / 2), l,
                    font=hf, fill=(0, 0, 0), anchor="mm"
                )
        return im

    # group words into 1-3 word chunks
    groups, cur = [], []
    for w in words:
        if cur and (
            len(cur) >= 3
            or w["s"] - cur[-1]["e"] > 0.45
            or re.search(r"[.?!,]$", cur[-1]["t"])
        ):
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)

    states = []
    for g in groups:
        for i, w in enumerate(g):
            t1 = g[i + 1]["s"] if i + 1 < len(g) else w["e"]
            states.append((w["s"], max(t1, w["s"] + 0.08), g, i))

    timeline, t, k = [], 0.0, 0
    blank = outdir / "blank.png"
    base().save(blank)

    for t0, t1, g, ai in states:
        if t0 > t + 0.02:
            timeline.append((blank, t0 - t))
        im = base()
        d  = ImageDraw.Draw(im)
        text   = [w["t"].upper() for w in g]
        widths = [d.textlength(x, font=cf_) for x in text]
        space  = d.textlength(" ", font=cf_)
        total  = sum(widths) + space * (len(text) - 1)
        scale_font = cf_
        if total > 1000:
            scale_font = font(int(84 * 1000 / total))
            widths = [d.textlength(x, font=scale_font) for x in text]
            space  = d.textlength(" ", font=scale_font)
            total  = sum(widths) + space * (len(text) - 1)
        x = 540 - total / 2
        for j, (word, wd) in enumerate(zip(text, widths)):
            d.text(
                (x, cap_y), word, font=scale_font, anchor="lm",
                fill=(255, 221, 0) if j == ai else (255, 255, 255),
                stroke_width=7, stroke_fill=(0, 0, 0)
            )
            x += wd + space
        p = outdir / f"c{k:04d}.png"
        im.save(p)
        k += 1
        start = max(t, t0)
        timeline.append((p, max(0.04, t1 - start)))
        t = start + max(0.04, t1 - start)

    if t < dur:
        timeline.append((blank, dur - t))

    lst = outdir / "list.ffconcat"
    body = ["ffconcat version 1.0"]
    for p, d_ in timeline:
        body += [f"file '{p.name}'", f"duration {d_:.3f}"]
    body.append(f"file '{timeline[-1][0].name}'")
    lst.write_text("\n".join(body) + "\n")
    return lst

# ─── STEP 4: Render final vertical Short ──────────────────────────────────────
def render(src, ss, dur, words, lst, out_mp4):
    """
    Layout: gameplay-only (no overlay cam detected)
    Blurred background fill + scaled gameplay centred
    """
    vf = (
        "[0:v]fps=30,split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "boxblur=30:3,eq=brightness=-0.15[bg];"
        "[b]scale=1080:-2[fg];"
        "[bg][fg]overlay=0:(H-h)/2[base]"
    )
    seam_y = 560
    cap_y  = 1420

    r = run([
        FFMPEG, "-y", "-loglevel", "error",
        "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-filter_complex",
        vf + ";[1:v]format=rgba[ov];[base][ov]overlay=0:0:eof_action=repeat:format=auto,"
             "format=yuv420p[v];"
             "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]",
        "-map", "[v]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart",
        str(out_mp4)
    ])
    if r.returncode != 0:
        raise RuntimeError("ffmpeg render failed")

# ─── STEP 5: Thumbnail ────────────────────────────────────────────────────────
def make_thumb(src, ss, out_jpg):
    run([FFMPEG, "-y", "-ss", f"{ss:.2f}", "-i", str(src),
         "-vframes", "1", "-update", "1", str(out_jpg)])

# ─── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    out_mp4  = OUT_DIR / f"{SLUG}.mp4"
    out_jpg  = OUT_DIR / f"{SLUG}.jpg"
    out_txt  = OUT_DIR / f"{SLUG}.txt"
    out_json = OUT_DIR / f"{SLUG}.json"
    cap_dir  = WORK / "cap"

    print("=" * 60)
    print(f"SOURCE : {SRC}")
    print(f"WINDOW : {CLIP_SS}s – {CLIP_SS + CLIP_DUR}s  ({CLIP_DUR}s)")
    print(f"OUTPUT : {out_mp4}")
    print("=" * 60)

    # 1. Audio → WAV
    wav = WORK / "slice.wav"
    print("\n[1/5] Extracting audio slice …")
    extract_audio(SRC, CLIP_SS, CLIP_DUR, wav)

    # 2. Transcribe
    print("\n[2/5] Transcribing …")
    words = transcribe(wav, WORK / "words")
    # ── Censor swear words in caption tokens ──────────────────────────────────
    for w in words:
        w["t"] = clean(w["t"])
    print(f"      {len(words)} word tokens (censored)")
    for w in words[:8]:
        print(f"      {w['s']:.2f}-{w['e']:.2f}  {w['t']}")

    # 3. Caption frames
    seam_y = 560
    cap_y  = 1420
    print("\n[3/5] Building caption frames …")
    lst = caption_frames(words, HOOK, seam_y, cap_y, CLIP_DUR, cap_dir)
    print(f"      ffconcat list: {lst}")

    # 4. Render
    print("\n[4/5] Rendering vertical Short …")
    render(SRC, CLIP_SS, CLIP_DUR, words, lst, out_mp4)
    size_mb = out_mp4.stat().st_size / 1e6
    print(f"      Rendered: {out_mp4}  ({size_mb:.1f} MB)")

    # 5. Thumbnail + metadata
    print("\n[5/5] Thumbnail + metadata …")
    make_thumb(SRC, CLIP_SS + 2, out_jpg)

    meta = {
        "title": clean(HOOK),
        "caption": clean(CAPTION),
        "hashtags": TAGS.split(),
        "source_url": "https://www.youtube.com/watch?v=Cz8u5zljQ1s",
        "streamer": "Typical Gamer",
        "clip_start": CLIP_SS,
        "clip_dur": CLIP_DUR,
        "layout": "gameplay-blurred-bg",
    }
    out_json.write_text(json.dumps(meta, indent=2))
    out_txt.write_text(
        f"TITLE: {clean(HOOK)}\n\nCAPTION:\n{clean(CAPTION)}\n\n{TAGS}\n\n"
        f"Source: Typical Gamer  https://www.youtube.com/watch?v=Cz8u5zljQ1s\n"
        f"Clip: {CLIP_SS}s – {CLIP_SS + CLIP_DUR}s\n"
    )

    print("\n✅  DONE")
    print(f"   Video   : {out_mp4}")
    print(f"   Thumb   : {out_jpg}")
    print(f"   Post    : {out_txt}")
    print(f"   Meta    : {out_json}")

    # Clean work dir
    shutil.rmtree(WORK, ignore_errors=True)

if __name__ == "__main__":
    main()
