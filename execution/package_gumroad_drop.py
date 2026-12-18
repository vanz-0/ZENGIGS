#!/usr/bin/env python3
"""
Gumroad Product Packaging Script
=================================
Packages rendered GTA 6 Short clips, thumbnails, metadata, and post kits
into a customer-ready distribution ZIP bundle with buyer README and master catalog.
"""

import json
import zipfile
from datetime import datetime
from pathlib import Path

ZENGIGS = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ZENGIGS / "output" / "dylan_page"
DELIVERABLES_DIR = ZENGIGS / "deliverables" / "gumroad_dylan_page_gta6"
ZIP_OUT = DELIVERABLES_DIR / "GTA6_DylanPage_Viral_Shorts_Vol1.zip"

README_CONTENT = """========================================================================
GTA 6 VIRAL SHORTS PACK — VOL. 1 (DYLAN PAGE MARATHON EDITION)
========================================================================
Thank you for picking up the GTA 6 Viral Shorts Pack!

This pack contains high-retention 9:16 vertical shorts extracted and
professionally edited from Dylan Page's historic GTA 6 stream launch.

------------------------------------------------------------------------
WHAT'S INCLUDED IN THIS FOLDER:
------------------------------------------------------------------------
For each clip, you receive:
1. [CLIP_NAME].mp4  -> 1080x1920 (9:16) 60fps vertical video
                       - AMD FidelityFX CAS upscaling
                       - Balanced dual-panel layout (streamer + wide gameplay)
                       - Centered dynamic 3-word yellow highlight subtitles
                       - EBU R128 speech-normalized audio (-14 LUFS)
2. [CLIP_NAME].jpg  -> High-resolution thumbnail frame for cover image
3. [CLIP_NAME].txt  -> Ready-to-copy Title, Caption, and SEO Hashtag kit
4. [CLIP_NAME].json -> Full metadata specs & timestamps

------------------------------------------------------------------------
HOW TO POST FOR MAXIMUM REACH & VIRALITY:
------------------------------------------------------------------------
1. YOUTUBE SHORTS:
   - Upload the .mp4 directly via YouTube Studio or YouTube App.
   - Copy the TITLE from the corresponding .txt file.
   - Paste the CAPTION and HASHTAGS into the description.
   - Select the included .jpg frame as your custom thumbnail.

2. TIKTOK:
   - Upload the .mp4 to TikTok.
   - Copy the short caption from the .txt file.
   - Use trending gaming sounds at 3-5% volume in the background if desired.
   - Add 3-5 relevant niche hashtags (#GTA6 #DylanPage #Gaming #Viral).

3. INSTAGRAM REELS:
   - Upload the .mp4.
   - Set the cover photo using the included .jpg.
   - Paste the caption and hashtags.
   - Share to both Feed and Reels tab.

------------------------------------------------------------------------
RECOMMENDED POSTING SCHEDULE:
------------------------------------------------------------------------
- Post 1-2 clips per day consistently.
- Best times for gaming content: 12:00 PM - 2:00 PM and 6:00 PM - 9:00 PM EST.

------------------------------------------------------------------------
LICENSE & USAGE RIGHTS:
------------------------------------------------------------------------
You have full commercial rights to publish and monetize these videos across
your YouTube, TikTok, Instagram, and Facebook gaming pages.
========================================================================
"""

def build_package():
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    mp4_files = sorted(OUTPUT_DIR.glob("*.mp4"))

    if not mp4_files:
        print("❌ No rendered MP4 clips found in", OUTPUT_DIR)
        return

    print(f"\n📦 Building Gumroad Distribution Package...")
    print(f"   Found {len(mp4_files)} clips in {OUTPUT_DIR}")

    # Build Master Catalog
    catalog_lines = [
        "Index,File Name,Hook Title,Duration (s),Caption Preview",
    ]

    files_to_pack = []

    for i, mp4 in enumerate(mp4_files, 1):
        slug = mp4.stem
        jpg = OUTPUT_DIR / f"{slug}.jpg"
        txt = OUTPUT_DIR / f"{slug}.txt"
        jsn = OUTPUT_DIR / f"{slug}.json"

        hook = "GTA 6 CLIP"
        caption = ""
        dur = "58"

        if jsn.exists():
            try:
                data = json.loads(jsn.read_text(encoding="utf-8"))
                hook = data.get("title", hook)
                caption = data.get("caption", "").replace('"', '""')
                dur = str(data.get("duration", dur))
            except Exception:
                pass

        catalog_lines.append(f'{i:02d},"{mp4.name}","{hook}",{dur},"{caption[:60]}..."')

        files_to_pack.append((mp4, f"Clips/{mp4.name}"))
        if jpg.exists():
            files_to_pack.append((jpg, f"Thumbnails/{jpg.name}"))
        if txt.exists():
            files_to_pack.append((txt, f"Post_Kits/{txt.name}"))
        if jsn.exists():
            files_to_pack.append((jsn, f"Metadata/{jsn.name}"))

    # Write Master Catalog and Readme
    readme_file = DELIVERABLES_DIR / "README_START_HERE.txt"
    readme_file.write_text(README_CONTENT, encoding="utf-8")
    files_to_pack.append((readme_file, "README_START_HERE.txt"))

    catalog_file = DELIVERABLES_DIR / "MASTER_CATALOG.csv"
    catalog_file.write_text("\n".join(catalog_lines), encoding="utf-8")
    files_to_pack.append((catalog_file, "MASTER_CATALOG.csv"))

    # Create ZIP archive
    print(f"🗜️  Compressing {len(files_to_pack)} assets into {ZIP_OUT.name}...")
    with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path, arc_name in files_to_pack:
            zf.write(file_path, arcname=f"GTA6_DylanPage_Shorts_Vol1/{arc_name}")

    zip_mb = ZIP_OUT.stat().st_size / (1024 * 1024)
    print(f"\n{'='*60}")
    print(f"✅ GUMROAD PACKAGE READY:")
    print(f"   ▶ Archive Path : {ZIP_OUT}")
    print(f"   ▶ Total Size   : {zip_mb:.1f} MB")
    print(f"   ▶ Clips Count  : {len(mp4_files)} fully edited Shorts")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    build_package()
