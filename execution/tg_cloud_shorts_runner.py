"""
Lightweight 6-hour Telegram Shorts Runner (for GitHub Actions / local cron).
Strictly limited to recent Short features:
  - 5 YouTube Shorts URLs -> <60s Top 5 progressive list compilation (Instagram safe zones)
  - 1 YouTube URL or uploaded MP4 -> single safe-zone Short
  - /ping or /status -> health reply in Telegram
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_channel_short as rcs

load_dotenv(".env")

# Cross-platform FFmpeg resolution (local Windows bundle or Linux PATH)
if Path("gta6-stream-clipper/bin/ffmpeg.exe").exists():
    FFMPEG = "gta6-stream-clipper/bin/ffmpeg.exe"
    FFPROBE = "gta6-stream-clipper/bin/ffprobe.exe"
else:
    FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
    FFPROBE = shutil.which("ffprobe") or "ffprobe"

rcs.FFMPEG = FFMPEG
rcs.FFPROBE = FFPROBE

WORK_DIR = Path(".tmp/tg_cloud_runner")
WORK_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR = Path("output/tg_cloud_shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = WORK_DIR / "last_update_id.txt"

YT_RE = re.compile(r"https?://(?:www\.|m\.)?(?:youtube\.com/(?:shorts/|watch\?v=)|youtu\.be/)[\w\-]+[^\s]*")


def tg_send_message(token: str, chat_id: int | str, text: str) -> None:
    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=20,
    )


def tg_send_video(token: str, chat_id: int | str, mp4_path: Path, caption: str) -> bool:
    size_mb = mp4_path.stat().st_size / (1024 * 1024)
    if size_mb > 49.0:
        tg_send_message(token, chat_id, f"Rendered {mp4_path.name} ({size_mb:.1f} MB) — exceeds 50 MB Telegram bot upload limit; download it from GitHub Actions artifacts.")
        return False
    with open(mp4_path, "rb") as f:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendVideo",
            data={"chat_id": chat_id, "caption": caption, "supports_streaming": "true"},
            files={"video": (mp4_path.name, f, "video/mp4")},
            timeout=180,
        )
    return r.ok


def probe_video(path: Path) -> tuple[int, int, float]:
    dim = subprocess.check_output(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0", str(path)],
        text=True,
    ).strip()
    dur = float(subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip())
    w, h = [int(x) for x in dim.split("x")]
    return w, h, dur


def download_yt(url: str, out_path: Path) -> tuple[bool, str]:
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-f", "bestvideo[height<=1920][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", str(out_path),
        url, "--quiet", "--no-warnings",
    ]
    if Path("cookies.txt").exists():
        cmd.extend(["--cookies", "cookies.txt"])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and out_path.exists():
        return True, ""
    return False, (res.stderr or res.stdout)[-400:]


def make_list_overlay(keywords: dict[int, str], revealed_ranks: set[int], active_rank: int, out_png: Path) -> Path:
    w, h = 440, 290
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(rcs.BOLD_FONT, 34)
    row_h = 54
    for r in range(1, 6):
        y = (r - 1) * row_h + 6
        if r in revealed_ranks:
            text = f"#{r}  {keywords[r]}"
            fill = (255, 214, 0, 255) if r == active_rank else (255, 255, 255, 255)
        else:
            text = f"#{r}"
            fill = (230, 230, 230, 210)
        draw.text((8, y + 2), text, font=font, fill=(0, 0, 0, 180), stroke_width=6, stroke_fill=(0, 0, 0, 180))
        draw.text((8, y), text, font=font, fill=fill, stroke_width=5, stroke_fill=(0, 0, 0, 255))
    img.save(out_png)
    return out_png


def process_top5(token: str, chat_id: int | str, urls: list[str], update_id: int) -> None:
    tg_send_message(token, chat_id, f"Building <60s Top 5 progressive compilation from {len(urls[:5])} links...")
    job_dir = WORK_DIR / f"job_{update_id}"
    job_dir.mkdir(parents=True, exist_ok=True)
    rcs.OUT_DIR = job_dir / "norm"
    rcs.OUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_clips = []
    for idx, url in enumerate(urls[:5], start=1):
        out_mp4 = job_dir / f"raw_{idx}.mp4"
        ok, err = download_yt(url, out_mp4)
        if not ok:
            tg_send_message(token, chat_id, f"Clip {idx} failed to download ({url}): {err[:200]}")
            return
        w, h, dur = probe_video(out_mp4)
        raw_clips.append((idx, out_mp4, w, h, dur))

    # Hook-first order (#3 -> #5 -> #4 -> #2 -> #1), total <= 58s
    order = [3, 5, 4, 2, 1]
    keywords = {r: f"Clip {r}" for r in range(1, 6)}
    norm_paths = {}
    for rank in order:
        idx, path, w, h, dur = raw_clips[rank - 1]
        use_dur = round(min(dur, 11.2), 2)
        crop_h = int(h * 0.60) // 2 * 2
        crop_y = int(h * 0.22) // 2 * 2
        slug = f"u{update_id}_r{rank}"
        ok = rcs.render_channel_short(
            slug=slug,
            header_title=f"Top {rank} Moment in GTA6",
            red_words=[f"{rank}", "Moment"],
            orange_words=["GTA6"],
            segments=[{
                "type": "gameplay",
                "source": str(path),
                "src_scale": f"{w}:{h}",
                "gp_crop": f"crop={w}:{crop_h}:0:{crop_y}",
                "start_s": 0.0,
                "dur_s": use_dur,
            }],
            captions=[],
        )
        if not ok:
            tg_send_message(token, chat_id, f"Failed rendering rank #{rank}.")
            return
        norm_paths[rank] = rcs.OUT_DIR / f"{slug}.mp4"

    final_mp4 = OUT_DIR / f"top5_{update_id}.mp4"
    cmd = [FFMPEG, "-y"]
    for rank in order:
        cmd.extend(["-i", str(norm_paths[rank])])

    revealed = set()
    for i, rank in enumerate(order):
        revealed.add(rank)
        badge = make_list_overlay(keywords, set(revealed), rank, job_dir / f"badge_{i}.png")
        cmd.extend(["-i", str(badge)])

    n = len(order)
    filters, v_labels, a_labels = [], [], []
    for i in range(n):
        filters.append(f"[{i}:v]fps=30,setsar=1[vbase{i}]")
        filters.append(f"[vbase{i}][{n + i}:v]overlay=50:440[vseg{i}]")
        filters.append(f"[{i}:a]aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo[aseg{i}]")
        v_labels.append(f"[vseg{i}]")
        a_labels.append(f"[aseg{i}]")
    filters.append(f"{''.join(v_labels)}concat=n={n}:v=1:a=0[vout]")
    filters.append(f"{''.join(a_labels)}concat=n={n}:v=0:a=1[aout]")

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        str(final_mp4),
    ])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        tg_send_message(token, chat_id, f"Compile error: {res.stderr[-300:]}")
        return
    tg_send_video(token, chat_id, final_mp4, f"Top 5 Progressive List (<60s) ready! [{final_mp4.name}]")


def process_single(token: str, chat_id: int | str, src_path: Path, update_id: int) -> None:
    w, h, dur = probe_video(src_path)
    use_dur = round(min(dur, 58.0), 2)
    rcs.OUT_DIR = OUT_DIR
    slug = f"short_{update_id}"
    crop_h = int(h * 0.60) // 2 * 2
    crop_y = int(h * 0.22) // 2 * 2
    ok = rcs.render_channel_short(
        slug=slug,
        header_title="CRAZY Moment in GTA6",
        red_words=["CRAZY"],
        orange_words=["GTA6"],
        segments=[{
            "type": "gameplay",
            "source": str(src_path),
            "src_scale": f"{w}:{h}",
            "gp_crop": f"crop={w}:{crop_h}:0:{crop_y}",
            "start_s": 0.0,
            "dur_s": use_dur,
        }],
        captions=[],
    )
    if ok:
        tg_send_video(token, chat_id, OUT_DIR / f"{slug}.mp4", f"Safe-zone Short ready! ({use_dur}s)")
    else:
        tg_send_message(token, chat_id, "Failed rendering single Short.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing.")

    offset = int(STATE_FILE.read_text().strip()) + 1 if STATE_FILE.exists() else None
    params = {"timeout": 5}
    if offset is not None:
        params["offset"] = offset
    r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", params=params, timeout=20).json()
    updates = r.get("result", [])
    print(f"Fetched {len(updates)} Telegram updates (offset={offset}).")
    if args.dry_run:
        return

    for u in updates:
        uid = u["update_id"]
        msg = u.get("message") or u.get("channel_post") or {}
        chat_id = (msg.get("chat") or {}).get("id")
        if not chat_id:
            STATE_FILE.write_text(str(uid))
            continue

        text = (msg.get("text") or msg.get("caption") or "").strip()
        urls = YT_RE.findall(text)

        if text.lower() in {"/ping", "/status", "ping", "status"}:
            tg_send_message(token, chat_id, "6h Cloud Shorts Runner is ONLINE. Send 5 YouTube Shorts links for a <60s Top 5, or 1 link/MP4 for a safe-zone Short.")
        elif len(urls) >= 5:
            process_top5(token, chat_id, urls, uid)
        elif len(urls) >= 1:
            dl = WORK_DIR / f"single_{uid}.mp4"
            ok, err = download_yt(urls[0], dl)
            if ok:
                process_single(token, chat_id, dl, uid)
            else:
                tg_send_message(token, chat_id, f"Download failed: {err[:200]}")
        elif msg.get("video") or msg.get("document"):
            media = msg.get("video") or msg.get("document")
            fi = requests.get(f"https://api.telegram.org/bot{token}/getFile?file_id={media['file_id']}", timeout=20).json()
            fpath = fi["result"]["file_path"]
            data = requests.get(f"https://api.telegram.org/file/bot{token}/{fpath}", timeout=60).content
            local_mp4 = WORK_DIR / f"tg_upload_{uid}.mp4"
            local_mp4.write_bytes(data)
            process_single(token, chat_id, local_mp4, uid)

        STATE_FILE.write_text(str(uid))


if __name__ == "__main__":
    main()
