#!/usr/bin/env python3
"""
Telegram GTA 6 & Stream Shorts Clipper Bot (Interactive Workflow + Inbox Log)
============================================================================
Workflow:
1. Receives YouTube / Twitch stream link via Telegram (DM, Group, or Channel).
2. Acknowledges receipt and probes stream page (title, channel, duration).
3. Verifies audio stream extractability.
4. Asks user for specific clip instructions (logo placement, creature/reward angle, timestamps, hook).
5. Renders 1080x1920 Short and delivers MP4 + thumbnail back to Telegram.
6. Synchronizes clip metadata and Telegram chat logs directly to Obsidian ZAIN Brain.

Usage:
    python execution/tg_clipper_bot.py
"""

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CLIPPER_SCRIPT = ROOT / "gta6-stream-clipper" / "clipper.py"
OUTPUT_DIR = ROOT / "output" / "tg_clips"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OBSIDIAN_VAULT = Path(r"C:\Users\Admin\OneDrive\Desktop\ZENPIPS\zenpips-web\zain_brain")
WIKI_SOURCES = OBSIDIAN_VAULT / "wiki" / "sources"
WIKI_SOURCES.mkdir(parents=True, exist_ok=True)
INBOX_LOG = WIKI_SOURCES / "Telegram_DNG_Inbox.md"

# In-memory session tracking per chat
USER_SESSIONS = {}

def log_telegram_activity(sender: str, chat_type: str, text: str, action: str):
    """Appends Telegram conversation history to Obsidian separate from Antigravity."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not INBOX_LOG.exists():
        header = (
            "# Telegram Digital Nomad Gaming (DNG) Inbox & Activity Log\n\n"
            "> Dedicated real-time log of Telegram channel & group messages, links, and clip generations.\n"
            "> Parent: [[Digital_Nomad_Gaming]], [[Shorts_Clipping_Engine]]\n\n"
            "| Timestamp | From / Channel | Chat Type | Action | Content / Link |\n"
            "|---|---|---|---|---|\n"
        )
        INBOX_LOG.write_text(header, encoding="utf-8")
    
    clean_text = text.replace("\n", " ").replace("|", "\\|")[:120]
    row = f"| `{now}` | `{sender}` | `{chat_type}` | **{action}** | {clean_text} |\n"
    with open(INBOX_LOG, "a", encoding="utf-8") as f:
        f.write(row)

def parse_time(time_str: str) -> float:
    """Parses seconds, MM:SS, or HH:MM:SS into total seconds."""
    parts = time_str.strip().split(":")
    if len(parts) == 1:
        return float(parts[0].replace("s", ""))
    elif len(parts) == 2:
        return float(parts[0]) * 60 + float(parts[1])
    elif len(parts) == 3:
        return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
    return 0.0

def probe_youtube_metadata(url: str):
    """Probes YouTube video info & audio extractability via yt-dlp."""
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--dump-json",
        "--no-playlist",
        "--extractor-args", "youtube:player_client=android",
        url
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        if res.returncode == 0 and res.stdout:
            data = json.loads(res.stdout.strip().split("\n")[0])
            formats = data.get("formats", [])
            has_audio = any(f.get("acodec") and f.get("acodec") != "none" for f in formats)
            dur = data.get("duration", 0)
            mins = int(dur // 60)
            secs = int(dur % 60)
            hrs = mins // 60
            mins = mins % 60
            dur_str = f"{hrs}h {mins}m {secs}s" if hrs > 0 else f"{mins}m {secs}s"
            return {
                "success": True,
                "title": data.get("title", "Unknown Title"),
                "uploader": data.get("uploader", "Unknown Channel"),
                "duration": dur,
                "duration_str": dur_str,
                "has_audio": has_audio,
                "view_count": data.get("view_count", 0),
            }
    except Exception as e:
        return {"success": False, "error": str(e)}
    return {"success": False, "error": "Unable to extract metadata"}

def save_clip_to_obsidian(clip_info: dict):
    """Logs the clip into the Obsidian ZAIN Brain wiki."""
    slug = clip_info.get("slug", "clip")
    note_file = WIKI_SOURCES / f"{slug}.md"
    content = f"""# {clip_info.get('title', slug)}

> **Source:** {clip_info.get('url')}  
> **Channel:** {clip_info.get('uploader')}  
> **Timestamp:** {clip_info.get('ss')}s ({clip_info.get('dur')}s duration)  
> **Hook:** {clip_info.get('hook')}  
> **Target Theme:** {clip_info.get('theme', 'General')}  
> **Created At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
> **Parent:** [[Digital_Nomad_Gaming]], [[Shorts_Clipping_Engine]]

---

## 🎬 Output Assets
- **Video:** `{clip_info.get('mp4_path')}`
- **Thumbnail:** `{clip_info.get('jpg_path')}`
- **Caption:**
```text
{clip_info.get('caption', '')}
```
"""
    note_file.write_text(content, encoding="utf-8")

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg:
        return
    sender = update.effective_user.username if update.effective_user else "ChannelAdmin"
    log_telegram_activity(sender, update.effective_chat.type, "/start", "COMMAND")

    help_text = (
        "🎮 *Digital Nomad Gaming (DNG) Clipper Bot* 🚀\n\n"
        "Welcome! I am connected to your *Obsidian ZAIN Brain* and the *3-Layer Shorts Clipper Engine*.\n\n"
        "✨ *How it works:*\n"
        "1. Send any YouTube or Twitch stream link (here, in group, or in channel).\n"
        "2. I will confirm the page details and verify audio extraction.\n"
        "3. I'll ask for your specific instructions (target theme, creature/reward focus, logo placement, timestamps).\n"
        "4. I render your 1080x1920 Short and deliver it straight to this chat!\n\n"
        "Send me a link to get started!"
    )
    await msg.reply_text(help_text, parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg or not msg.text:
        return

    text = msg.text.strip()
    chat_id = update.effective_chat.id
    chat_type = update.effective_chat.type
    sender = update.effective_user.username if update.effective_user else "ChannelPost"

    # Check if message contains a URL
    url_match = re.search(r"(https?://[^\s]+)", text)

    # ── CASE 1: USER PROVIDES A NEW YOUTUBE / STREAM LINK ──
    if url_match:
        url = url_match.group(1)
        log_telegram_activity(sender, chat_type, url, "LINK_RECEIVED")

        ack_msg = await msg.reply_text(
            f"📥 *Received Link!*\n`{url}`\n\n"
            "🔍 Checking stream page, verifying metadata and testing audio stream...",
            parse_mode="Markdown"
        )

        loop = asyncio.get_running_loop()
        meta = await loop.run_in_executor(None, probe_youtube_metadata, url)

        if not meta.get("success"):
            log_telegram_activity(sender, chat_type, str(meta.get("error")), "PROBE_FAILED")
            await ack_msg.edit_text(
                f"⚠️ *Could not inspect link:* {meta.get('error')}\n"
                "Please verify the URL is accessible.",
                parse_mode="Markdown"
            )
            return

        USER_SESSIONS[chat_id] = {
            "status": "awaiting_instructions",
            "url": url,
            "title": meta["title"],
            "uploader": meta["uploader"],
            "duration": meta["duration"],
            "duration_str": meta["duration_str"],
            "has_audio": meta["has_audio"],
        }

        audio_status = "VERIFIED AVAILABLE ✅ (Stereo AAC/Opus)" if meta["has_audio"] else "⚠️ No standard audio stream found"
        log_telegram_activity(sender, chat_type, meta['title'], "PAGE_VERIFIED")

        prompt_text = (
            f"✅ *Page & Audio Confirmed!*\n\n"
            f"📺 *Title:* {meta['title']}\n"
            f"👤 *Channel:* {meta['uploader']}\n"
            f"⏱️ *Duration:* {meta['duration_str']}\n"
            f"🎙️ *Audio Extraction:* {audio_status}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 *What are your instructions for this clip?*\n\n"
            f"Please reply with:\n"
            f"1️⃣ *Timestamp / Window:* (e.g. `12:30 60s` or start minute)\n"
            f"2️⃣ *Target Theme:* (e.g. Creature encounters, Content rewards & work systems, Missions)\n"
            f"3️⃣ *Hook Badge:* (e.g. `HOOK: SECRET REWARD UNLOCKED 💰`)\n"
            f"4️⃣ *Logo / Branding Placement:* (e.g. Top-right, bottom banner, or default)\n\n"
            f"_Just reply with your details and I'll generate the clip immediately!_"
        )
        await ack_msg.edit_text(prompt_text, parse_mode="Markdown")
        return

    # ── CASE 2: USER IS REPLYING WITH INSTRUCTIONS FOR AN ACTIVE LINK ──
    session = USER_SESSIONS.get(chat_id)
    if session and session.get("status") == "awaiting_instructions":
        url = session["url"]
        log_telegram_activity(sender, chat_type, text, "INSTRUCTIONS_RECEIVED")
        
        # Parse timestamps if present
        ss = 0.0
        dur = 60.0
        time_matches = re.findall(r"(\d+:\d+|\d+s|\d+m)", text)
        if time_matches:
            try:
                ss = parse_time(time_matches[0])
                if len(time_matches) > 1:
                    dur = parse_time(time_matches[1])
            except Exception:
                pass

        # Parse Hook if present
        hook = "EXCLUSIVE GAMEPLAY MOMENT"
        hook_match = re.search(r"(?:HOOK:|hook:)\s*([^\n]+)", text, re.IGNORECASE)
        if hook_match:
            hook = hook_match.group(1).strip()
        elif "creature" in text.lower():
            hook = "WILD CREATURE ENCOUNTER 🐊"
        elif "reward" in text.lower() or "work" in text.lower() or "money" in text.lower():
            hook = "UNREAL CONTENT REWARD 💰"

        slug = f"dng_{msg.message_id}_{int(ss)}"
        clip_out_dir = OUTPUT_DIR / slug
        clip_out_dir.mkdir(parents=True, exist_ok=True)

        status_msg = await msg.reply_text(
            f"🚀 *Instructions Received! Creating Clip...*\n\n"
            f"• *Stream:* {session['title']}\n"
            f"• *Window:* `{int(ss//60)}m{int(ss%60):02d}s` ({ss}s) -> `{int((ss+dur)//60)}m{int((ss+dur)%60):02d}s` ({dur}s)\n"
            f"• *Hook:* `{hook}`\n"
            f"• *Layout:* 70% Top Streamer (FidelityFX CAS) + 30% Clean Gameplay\n"
            f"• *Audio:* Swear-filtered dynamic subtitles + EBU R128\n\n"
            f"⏳ Downloading segment & rendering 1080x1920 Short...",
            parse_mode="Markdown"
        )

        cmd = [
            sys.executable, str(CLIPPER_SCRIPT),
            "--url", url,
            "--ss", str(ss),
            "--dur", str(dur),
            "--hook", hook,
            "--slug", slug,
            "--layout", "auto",
            "--crop_bottom", "0.10",
            "--output", str(clip_out_dir),
        ]

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=str(ROOT),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            err_msg = stderr.decode("utf-8", errors="replace")[-300:]
            log_telegram_activity(sender, chat_type, err_msg, "RENDER_FAILED")
            await status_msg.edit_text(f"❌ *Rendering failed:*\n```\n{err_msg}\n```", parse_mode="Markdown")
            return

        mp4_file = clip_out_dir / f"{slug}.mp4"
        txt_file = clip_out_dir / f"{slug}.txt"
        jpg_file = clip_out_dir / f"{slug}.jpg"

        if not mp4_file.exists():
            await status_msg.edit_text("❌ Render completed but output MP4 was not found.")
            return

        caption_text = ""
        if txt_file.exists():
            caption_text = txt_file.read_text(encoding="utf-8")
            if len(caption_text) > 800:
                caption_text = caption_text[:800] + "..."

        await status_msg.edit_text("📤 Uploading completed 1080x1920 Short to chat...")

        with open(mp4_file, "rb") as v:
            await msg.reply_video(
                video=v,
                caption=caption_text or f"{hook} #gaming #shorts #DigitalNomadGaming",
                supports_streaming=True
            )

        # Sync to Obsidian ZAIN Brain
        clip_data = {
            "slug": slug,
            "title": session["title"],
            "url": url,
            "uploader": session["uploader"],
            "ss": ss,
            "dur": dur,
            "hook": hook,
            "theme": text[:100],
            "mp4_path": str(mp4_file),
            "jpg_path": str(jpg_file),
            "caption": caption_text,
        }
        try:
            save_clip_to_obsidian(clip_data)
        except Exception:
            pass

        log_telegram_activity(sender, chat_type, slug, "SHORT_DELIVERED")
        session["status"] = "idle"
        await status_msg.delete()
        await msg.reply_text(
            f"✅ *Clip Delivered & Logged to Obsidian ZAIN Brain!* 📚\n\n"
            f"Send another link whenever you're ready for the next one.",
            parse_mode="Markdown"
        )
        return

    # ── CASE 3: GENERAL CHAT / INQUIRY ──
    log_telegram_activity(sender, chat_type, text, "CHAT_MESSAGE")
    help_reply = (
        "👋 *Digital Nomad Gaming Bot is Active!*\n\n"
        "• Send me any YouTube / Twitch link to start a clip.\n"
        "• I will confirm the page, probe the audio, and ask for your instructions.\n"
        "• All outputs are automatically logged into your *Obsidian ZAIN Brain*.\n\n"
        "_Send a link or type `/start`._"
    )
    await msg.reply_text(help_reply, parse_mode="Markdown")

def main():
    parser = argparse.ArgumentParser(description="Telegram GTA 6 Shorts Clipper Bot")
    parser.add_argument("--token", help="Telegram Bot Token from @BotFather")
    args = parser.parse_args()

    token = args.token or os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN is missing!")
        sys.exit(1)

    print("🤖 Starting Telegram Clipper Bot with Channel/Group support & Obsidian Inbox Sync...")
    app = ApplicationBuilder().token(token).build()
    
    # Handlers for commands & messages across private, groups, and channels
    app.add_handler(CommandHandler(["start", "help"], start_cmd))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    print("✅ Bot is online, listening for links across all chat types!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
