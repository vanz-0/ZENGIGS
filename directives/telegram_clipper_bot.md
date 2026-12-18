# Telegram Stream Shorts Clipper Bot (Directive)

## Goal
Enable clipping of YouTube and Twitch gameplay streams directly from a mobile phone via a private Telegram Bot, returning complete 1080x1920 (9:16 vertical) Shorts ready for distribution.

## Architecture
- **Layer 1 (Directive):** `directives/telegram_clipper_bot.md`
- **Layer 2 (Orchestration):** Telegram polling handler in `execution/tg_clipper_bot.py`
- **Layer 3 (Execution):** `gta6-stream-clipper/clipper.py` with:
  - Streamer Facecam Enhancer (`hqdn3d` denoise + `unsharp` sharpening + `eq` vibrant pop + `lanczos` upscale)
  - Native Subtitle Bar Crop (10% bottom gameplay crop to eliminate uncensored profanity subtitles)
  - Multi-engine AI karaoke subtitles (`openai-whisper` + dynamic highlight cadence)
  - Profanity filter (`clean()` with `*` replacement)
  - EBU R128 audio normalization

## Setup Instructions (1 Minute)
1. Open Telegram on your phone and search for `@BotFather`.
2. Send `/newbot` and follow the prompts to choose a name and username (e.g. `MyGTA6ClipperBot`).
3. Copy the HTTP API token provided by BotFather.
4. Add the token to your `.env` file:
   ```env
   TELEGRAM_BOT_TOKEN="your_bot_token_here"
   ```
   Or run directly:
   ```bash
   python execution/tg_clipper_bot.py --token "your_bot_token_here"
   ```

## Telegram Commands & Input Formats
Send any of the following to your bot in Telegram:
- `https://youtube.com/watch?v=akHGlswhaYI`
- `https://youtube.com/watch?v=akHGlswhaYI 58:00 60s`
- `https://youtube.com/watch?v=akHGlswhaYI 58:00 65s HOOK: WE ARE IN VICE CITY`

## Output
The bot replies immediately with the status, downloads only the requested stream window, renders the full vertical Short, and sends back:
- Playable 1080x1920 MP4 video directly in chat.
- Ready-to-copy social media caption with tags.
- High-res cover thumbnail image.
