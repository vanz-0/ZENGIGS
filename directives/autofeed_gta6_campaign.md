# SOP: AutoFeed × GTA 6 – Faceless Content Automation Campaign

## 1. Campaign Overview & Financial Terms
- **Campaign Name:** AutoFeed × GTA 6 – Faceless Content Automation Campaign
- **Official Website (Bio Link):** `https://www.autofeed.ai/`
- **Official Discord:** `https://discord.gg/TbgcV567U`
- **Official Drive Assets Folder:** `https://drive.google.com/drive/folders/1FKsuuOhv3rkh75P7Zbyl-kgZ5FNykCVi`
- **Total Campaign Budget:** $1,000
- **CPM Rate:** $1.00 per 1,000 eligible & verified views
- **Payout Limits:** $2 minimum (2,000 views) — **$150 maximum cap** (150,000+ views)

---

## 2. Mandatory Compliance Rules (Non-Negotiable)
1. **GTA 6 Content Only (Section A):** Every video must start with engaging GTA 6 gameplay, streamer clips, or streamer reactions. No fixed duration required for Section A (recommended 14–18s so total runtime stays ~26–30s).
2. **Official Watermark Throughout Section A:** Overlay `assets/autofeed/watermarks/wm_1_15-12-17.png` (black pill `autofeed.ai`) continuously throughout **all of Section A** (top, middle, or bottom; original aspect ratio preserved; clearly legible; never blocking faces/core action).
3. **Unmodified End-Card (Section B):** Append `assets/autofeed/AutoFeed_Product_Demo_&_Branding.mp4` (`11.54s`) **completely unmodified** immediately after Section A. Never trim, speed up, crop, filter, rearrange, or overlay a second watermark onto Section B. Keep Section B's original audio.
4. **Tier 1 Audience Target:** Target **40–50%+** views from **USA, UK, Canada, and Australia**. Organic traffic only.
5. **Social Media Bio & Caption Disclosures:**
   - Profile bio **must** contain exact URL `https://www.autofeed.ai/` (no custom affiliate/tracking links).
   - Every published caption **must** include both **`autofeed.ai`** and **`#ad`**.
6. **Campaign Isolation:** Never mix AutoFeed watermarked videos with the *Things I Could've Said* music promo campaign (which forbids all logos/watermarks).

---

## 3. Local Assets & Deterministic Pipeline
- **Watermarks:** `assets/autofeed/watermarks/` (`wm_1_15-12-17.png` primary black pill)
- **End-Card Demo:** `assets/autofeed/AutoFeed_Product_Demo_&_Branding.mp4`
- **References:** `assets/autofeed/references/` (`1796204242147.jpg`, `VID_20261201_213634_341_bsl.mp4`)
- **Script:** `execution/render_autofeed_campaign.py`
- **Output Directory:** `output/campaign_autofeed/`
- **Per-Clip Deliverables:** `.mp4` (`1080×1920`, `30fps`), `.jpg` thumbnail, `.txt` post kit (includes `autofeed.ai` & `#ad`), `.json` metadata.
