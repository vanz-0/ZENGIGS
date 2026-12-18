# GTA 6 Stream Clipping Pipeline (SOP)

## Purpose & Scope
Production of vertical 1080x1920 short-form video clips (YouTube Shorts, TikTok, Instagram Reels) from long-form GTA 6 live streams.

---

## 1. Visual Layout Specifications

### True Split Format (Streamer + Gameplay Separation)
- **Top Section (y=80 to y=800):** Streamer facecam/reaction cropped from the live stream layout and zoomed/centered to fill `1080x720`.
- **Divider Seam (y=810):** Bold yellow hook title badge (`font=Arial`, `fontsize=52`, `box=1:boxcolor=black@0.85:boxborderw=18:x=(w-text_w)/2:y=810`).
- **Bottom Section (y=880 to y=1840):** Gameplay action cropped from the stream frame to focus on vehicles/combat/events and scaled to `1080x960`.
- **Background:** Black solid canvas `1080x1920`.

### Branding & Logo Guidelines
- **Zero Logos Policy:**
  - **ClickUp / Hire Clippers logo: Permanently removed** from all clips.
  - **Vavada logo: Permanently removed** from all clips.
  - No watermarks, sponsor badges, or external overlays. The clips are completely clean.

---

## 2. Creator Facecam Crop Configurations (1920x1080 Source)
To ensure reliable alignment across streams of different resolutions, raw input is normalized via `scale=1920:1080`:

| Creator | Facecam Crop | Gameplay Region Crop |
|---|---|---|
| **Kai Cenat** | `crop=392:220:0:432` | `crop=1215:1080:392:0` |
| **Jynxzi** | `crop=600:465:0:615` | `crop=1215:1080:400:0` |
| **TheBurntPeanut** | `crop=320:375:320:615` | `crop=1215:1080:400:0` |

---

## 3. Deterministic Pipeline Script
- Located at: `execution/render_45_clips_pipeline.py`
- Output directories:
  - `output/campaign_45/kai_cenat/`
  - `output/campaign_45/jynxzi/`
  - `output/campaign_45/peanut/`
- Deliverables per clip: `.mp4` video, `.jpg` thumbnail (at 4s), `.txt` post kit, `.json` metadata.

---

## 4. Channel Growth Shorts Rules (`output/channel_shorts/` & `execution/render_channel_short.py`)

### Universal 2-Step Clipping Rule
1. **Phase 1 — Raw Candidate Clips (Approval First):** Whenever clipping a creator, immediately cut 3–5 raw unedited candidate clips and present them to the user for selection before doing any heavy editing.
2. **Phase 2 — Editing Phase:** Only approved clips move into `render_channel_short.py`.

### Instagram / Reels Safe-Zone Layout (1080x1920)
Based on the Telegram safe-zone guide (`4:5` feed = `1080x1350` at `y=285..1635`; `1:1` profile = `1080x1080` at `y=420..1500`; Cyan safe zone = `1010x1280` at `y=320..1600`):
- **Top Void (`y=0..285`):** Pure black — **NO text or content** at the very top (`y < 285` gets cropped in `4:5` and `1:1`).
- **Topic Header (`y=285..420`, `1080x135`, `max_w=960`):** Centered inside the `4:5` / safe-zone top band (`y>=310` for text) describing the in-game action.
- **Facecam (`y=420..920`, `1080x500`):** Starts at `y=420` (top of `1:1` profile frame) with natural unstretched proportions.
- **Gameplay (`y=920..1635`, `1080x715`):** Clean gameplay cropped to exclude baked-in streamer subtitles/minimaps.
- **Bottom Extension (`y=1635..1920`, `1080x285`):** Dark blurred gameplay extension — **NO text** below `y=1600`.
- **Speech-Synced Captions:**
  - Placed **just below the facecam/gameplay cut** (`y=945`, inside the `1:1` and `4:5` safe zones where viewers watch the action) or at `y=875` across the seam during B&W slow-mo.
  - **Zero overlap:** Every caption's `end_s` must strictly precede the next caption's `start_s` (`end_s <= next_start_s - 0.03`). Never render two captions simultaneously.
