# SOP: Mahaji, Xaiah & Ominousyl - “Things I Could've Said” Music Promo Campaign

## 1. Campaign Overview & Mandatory Rules

| Parameter | Specification | Strict Requirement |
|---|---|---|
| **Track** | “Things I Could've Said” by Mahaji, Xaiah & OminousyL | Must use official track audio |
| **Mandatory Audio Start Time** | **2:34 (154.0 seconds)** | **STRICT REQUIREMENT:** Song must start at 2:34 for full duration |
| **Audio Clarity** | Music must be heard clearly | Cannot be drowned out by sound effects |
| **Duration** | **20 – 30 seconds** | Minimum 20s required, ideal 26–30s |
| **Required Niche** | **GTA Content Only** | GTA 6 edits, cinematic clips, character stories, nostalgia |
| **Visual Format** | **Vertical 1080×1920 (9:16)** | Full bleed cinematic vertical for Shorts/TikTok/Reels |
| **Branding Policy** | **Zero Logos / No Ads** | No ClickUp, no Vavada, no watermarks, no sponsor banners |
| **Post Retention** | 8 Weeks Minimum | Do not delete posts before 8 weeks |

### Official Platform Sound Links (Required for Posting)
- **Instagram Audio:** `https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==`
- **TikTok Audio:** `https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/`
- **YouTube Shorts Audio:** `https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP`

---

## 2. Creative & Content Strategy

The song is melancholic, atmospheric, and emotional. Edits must complement the vibe:
1. **Vice City Golden Hour / Sunsets:** Beautiful lighting, pink/purple sky gradients matching the song's aesthetic.
2. **Lucia & Jason Relationship:** Loyalty, crime partners, tension, *"Trust?"* emotional beats.
3. **Nighttime Neon Highway Cruising:** Relaxing yet evocative night drives across bridges and neon avenues.
4. **Cinematic Transitions:** Slow pans, beat-synced cuts, high visual fidelity.

---

## 3. Curated Top 10 Video Concepts

| # | Concept Slug | Focus | Visual Beats | Target Duration |
|---|---|---|---|---|
| 01 | `things-01-vice-city-sunset` | Aesthetic / Golden Hour | Vice City beach, pastel sunsets, ocean reflections | 26s |
| 02 | `things-02-lucia-jason-trust` | Character Story / Emotion | Prison interview, bank heist, hotel bed scene, "Trust" | 28s |
| 03 | `things-03-neon-night-drive` | Atmospheric / Night Driving | High-speed cruise through neon Ocean Drive in the rain | 27s |
| 04 | `things-04-highway-getaway` | Cinematic Action | Lucia leaning out of convertible on Overseas Highway | 26s |
| 05 | `things-05-supercar-sunset-drift` | Car Aesthetic | Sunset drifting around palm tree boulevards | 25s |
| 06 | `things-06-gta-nostalgia-evolution` | Nostalgia | Vice City 2002 to GTA 6 Vice City 2026 | 28s |
| 07 | `things-07-rooftop-skyline-view` | Environment / Scenery | Skyscraper vantage overlooking glowing city at dusk | 26s |
| 08 | `things-08-lucia-solitary-reflection` | Emotional Close-up | Lucia contemplating life through prison & getaway windows | 25s |
| 09 | `things-09-ocean-drive-lowriders` | Nightlife & Culture | Vice Beach night culture, lowriders, crowd energy | 27s |
| 10 | `things-10-overseas-highway-horizon` | Farewell / Climax | Driving into the infinite ocean sunset on the highway | 30s |

---

## 4. Deterministic Pipeline Execution

- **Audio Asset:** `assets/music_promo/things_i_couldve_said_2m34s.wav` (extracted directly from 2:34.000)
- **Script:** `execution/render_music_promo_pipeline.py`
- **Output:** `output/campaign_music_promo/`
- **Per Clip Deliverables:**
  - `<slug>.mp4` (1080×1920 60fps h264 vertical video)
  - `<slug>.jpg` (thumbnail frame at 4s)
  - `<slug>.txt` (complete post kit: caption, hashtags, platform sound URLs)
  - `<slug>.json` (campaign metadata and audio timestamp proof)
