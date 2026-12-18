#!/usr/bin/env python3
"""
Generate High-Converting Gumroad Visual Assets
==============================================
Creates:
1. gumroad_cover_1280x720.png      -> Main widescreen product banner
2. gumroad_thumbnail_600x600.png    -> Square product card thumbnail
3. gumroad_slide_whats_inside.png   -> Showcase slide with feature breakdown
4. gumroad_slide_layout_demo.png    -> Showcase slide with layout breakdown
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ZENGIGS = Path(__file__).resolve().parent.parent
OUT_DIR = ZENGIGS / "deliverables" / "gumroad_dylan_page_gta6" / "marketing_assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_VIDS = ZENGIGS / "output" / "dylan_page"
LOGO_PATH = ZENGIGS / "gta6-stream-clipper" / "assets" / "dylan_page_logo.png"

def get_font(size: int, bold: bool = True):
    font_names = [
        "C:/Windows/Fonts/ariblk.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/impact.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for fn in font_names:
        if os.path.exists(fn):
            try:
                return ImageFont.truetype(fn, size)
            except Exception:
                pass
    return ImageFont.load_default()

def create_main_cover():
    """1280x720 Gumroad Main Product Cover Banner."""
    W, H = 1280, 720
    # Background: darkened, blurred gameplay from diner heist
    bg_src = OUTPUT_VIDS / "dylan-mission1-diner-heist.jpg"
    if bg_src.exists():
        bg = Image.open(bg_src).convert("RGBA")
        bg = bg.resize((W, H), Image.Resampling.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=18))
        enhancer = ImageEnhance.Brightness(bg)
        bg = enhancer.enhance(0.40)
    else:
        bg = Image.new("RGBA", (W, H), (15, 17, 23, 255))

    draw = ImageDraw.Draw(bg)

    # Left accent glow / gradient bar
    draw.rectangle([0, 0, 8, H], fill=(255, 222, 0, 255)) # Yellow neon accent

    # Add Dylan Page logo if present
    if LOGO_PATH.exists():
        logo = Image.open(LOGO_PATH).convert("RGBA")
        logo = logo.resize((84, 84), Image.Resampling.LANCZOS)
        # Circular mask
        mask = Image.new("L", (84, 84), 0)
        draw_m = ImageDraw.Draw(mask)
        draw_m.ellipse((0, 0, 84, 84), fill=255)
        bg.paste(logo, (60, 45), mask)

    # Top Category Badge
    font_badge = get_font(18, bold=True)
    draw.rounded_rectangle([160, 52, 460, 88], radius=6, fill=(255, 222, 0, 240))
    draw.text((175, 60), "GTA 6 VIRAL SHORTS PACK  VOL. 1", font=font_badge, fill=(10, 10, 15, 255))

    # Main Headline
    font_title = get_font(52, bold=True)
    draw.text((60, 120), "DYLAN PAGE GTA 6", font=font_title, fill=(255, 255, 255, 255))
    draw.text((60, 185), "VIRAL CLIPS VAULT", font=font_title, fill=(255, 222, 0, 255))

    # Subhead
    font_sub = get_font(24, bold=False)
    draw.text((60, 260), "12 Professionally Edited 9:16 Vertical Shorts", font=font_sub, fill=(230, 235, 245, 255))
    draw.text((60, 295), "Instant Download + Pre-Written Post Kits (Titles & Captions)", font=font_sub, fill=(180, 190, 205, 255))

    # Feature checklist pill boxes
    font_pill = get_font(18, bold=True)
    features = [
        "1080x1920 60FPS",
        "Dynamic Yellow Subtitles",
        "Speech-Normalized Audio",
        "Full Commercial Rights",
    ]
    for idx, feat in enumerate(features):
        x = 60 + (idx % 2) * 290
        y = 350 + (idx // 2) * 48
        draw.rounded_rectangle([x, y, x + 270, y + 36], radius=6, fill=(30, 35, 48, 220), outline=(60, 70, 95, 255))
        draw.text((x + 16, y + 8), f" " + feat, font=font_pill, fill=(240, 245, 255, 255))

    # Pricing badge bottom left
    draw.rounded_rectangle([60, 480, 360, 570], radius=10, fill=(255, 222, 0, 255))
    font_price_tag = get_font(20, bold=True)
    font_price = get_font(54, bold=True)
    draw.text((80, 492), "TEST LAUNCH PRICE", font=font_price_tag, fill=(20, 20, 20, 255))
    draw.text((80, 510), "$4.80", font=font_price, fill=(10, 10, 10, 255))
    font_strike = get_font(24, bold=False)
    draw.text((250, 526), "$27.00", font=font_strike, fill=(100, 100, 100, 255))
    draw.line([(245, 540), (330, 540)], fill=(180, 30, 30, 255), width=3)

    # Right Side: 2 Overlapping Floating Smartphone Mockups showing actual clips
    sample_1_p = OUTPUT_VIDS / "dylan-mission1-police-tackle-arrest.jpg"
    sample_2_p = OUTPUT_VIDS / "dylan-mission1-diner-heist.jpg"

    def paste_mockup(img_path, pos, scale_w, scale_h, rot_angle=0):
        if not img_path.exists():
            return
        im = Image.open(img_path).convert("RGBA")
        im = im.resize((scale_w, scale_h), Image.Resampling.LANCZOS)
        # Add phone border
        bordered = Image.new("RGBA", (scale_w + 12, scale_h + 12), (30, 35, 45, 255))
        bordered.paste(im, (6, 6))
        if rot_angle != 0:
            bordered = bordered.rotate(rot_angle, expand=True, resample=Image.Resampling.BICUBIC)
        bg.paste(bordered, pos, bordered)

    paste_mockup(sample_1_p, (740, 60), 260, 460, rot_angle=-6)
    paste_mockup(sample_2_p, (920, 100), 270, 480, rot_angle=5)

    # Bottom footer tag
    font_footer = get_font(18, bold=False)
    draw.text((60, 640), "Compatible with YouTube Shorts  TikTok  Instagram Reels", font=font_footer, fill=(160, 175, 195, 255))

    out_file = OUT_DIR / "gumroad_cover_1280x720.png"
    bg.convert("RGB").save(out_file, "PNG", quality=95)
    print(" Created:", out_file.name)

def create_square_thumbnail():
    """600x600 Gumroad Card / Avatar Thumbnail."""
    S = 600
    bg_src = OUTPUT_VIDS / "dylan-mission1-police-tackle-arrest.jpg"
    if bg_src.exists():
        bg = Image.open(bg_src).convert("RGBA")
        bg = bg.resize((S, S), Image.Resampling.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=12))
        enhancer = ImageEnhance.Brightness(bg)
        bg = enhancer.enhance(0.45)
    else:
        bg = Image.new("RGBA", (S, S), (20, 22, 30, 255))

    draw = ImageDraw.Draw(bg)

    # Yellow top border
    draw.rectangle([0, 0, S, 8], fill=(255, 222, 0, 255))

    # Center floating phone frame
    sample_p = OUTPUT_VIDS / "dylan-mission1-diner-heist.jpg"
    if sample_p.exists():
        sp = Image.open(sample_p).convert("RGBA")
        sp = sp.resize((240, 426), Image.Resampling.LANCZOS)
        phone = Image.new("RGBA", (252, 438), (35, 40, 55, 255))
        phone.paste(sp, (6, 6))
        bg.paste(phone, (S - 275, 70), phone)

    # Left text content
    font_badge = get_font(15, bold=True)
    draw.rounded_rectangle([30, 40, 260, 68], radius=4, fill=(255, 222, 0, 255))
    draw.text((42, 46), "12 READY-TO-POST SHORTS", font=font_badge, fill=(15, 15, 20, 255))

    font_t1 = get_font(38, bold=True)
    draw.text((30, 95), "GTA 6", font=font_t1, fill=(255, 255, 255, 255))
    draw.text((30, 140), "DYLAN", font=font_t1, fill=(255, 222, 0, 255))
    draw.text((30, 185), "PAGE", font=font_t1, fill=(255, 222, 0, 255))

    font_sub = get_font(16, bold=False)
    draw.text((30, 245), "Viral Gaming", font=font_sub, fill=(220, 230, 245, 255))
    draw.text((30, 268), "Shorts Vault", font=font_sub, fill=(180, 195, 215, 255))

    # Price pill
    draw.rounded_rectangle([30, 430, 240, 520], radius=8, fill=(255, 222, 0, 255))
    font_p1 = get_font(16, bold=True)
    font_p2 = get_font(46, bold=True)
    draw.text((45, 440), "TEST PRICE", font=font_p1, fill=(20, 20, 20, 255))
    draw.text((45, 460), "$4.80", font=font_p2, fill=(10, 10, 10, 255))

    # Bottom pill
    draw.rounded_rectangle([30, 545, S - 30, 580], radius=4, fill=(30, 35, 48, 240))
    font_foot = get_font(14, bold=True)
    draw.text((50, 554), "1080x1920 60FPS  DYNAMIC SUBTITLES  POST KITS", font=font_foot, fill=(240, 245, 255, 255))

    out_file = OUT_DIR / "gumroad_thumbnail_600x600.png"
    bg.convert("RGB").save(out_file, "PNG", quality=95)
    print(" Created:", out_file.name)

def create_slide_whats_inside():
    """1280x720 Carousel Slide 2: What's inside."""
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (18, 20, 28, 255))
    draw = ImageDraw.Draw(im)

    # Top Header
    draw.rectangle([0, 0, W, 6], fill=(255, 222, 0, 255))
    font_h = get_font(42, bold=True)
    draw.text((60, 45), "WHAT'S INSIDE THE PACK", font=font_h, fill=(255, 255, 255, 255))
    font_sub = get_font(20, bold=False)
    draw.text((60, 105), "12 Curated, High-Retention Story Arcs from Dylan Page's GTA 6 Marathon", font=font_sub, fill=(180, 190, 210, 255))

    # 12 Clips 2-column checklist
    clips = [
        ("01", "VICE CITY HERE WE COME (57s)", "13-Year Countdown & Historic Launch"),
        ("02", "PASSENGER PRINCESS IN GTA 6 (56s)", "Lucia Takes the Wheel Meme Moment"),
        ("03", "FIRST HEIST IN GTA 6 (56s)", "Armed Diner Holdup & Cash Register"),
        ("04", "IM ABOUT TO GET ARRESTED IN GTA 6 (60s)", "Alleyway Fence Parkour Police Tackle"),
        ("05", "FIGHTING ALLIGATORS IN GTA 6 (58s)", "Swamp Cabin Shotgun Alligator Attack"),
        ("06", "DYLANS FIRST GTA 6 SHOOTOUT (55s)", "Open-Field Flank Gunfight & Wasted"),
        ("07", "GTA 6 IS SO UNHINGED (56s)", "Street Robbery & Reversing into Cops"),
        ("08", "STEALING A TRUCK AND BOAT IN GTA 6 (58s)", "Truck Towing Boat Getaway Under Fire"),
        ("09", "THE GTA 6 CRUISE SHIP IS MASSIVE (55s)", "First Look Nautical Giant Exploration"),
        ("10", "GTA 6 CAR CHASES ARE CRAZY (58s)", "Cruiser Rollover & Flip Physics"),
        ("11", "DYLAN SPEEDRUNNING TO FINISH GTA 6 (58s)", "Story Speedrun Launch Hype"),
        ("12", "DYLAN FORGOT TO BUY AMMO IN GTA 6 (58s)", "Gun Shop Ambush With Empty Clip"),
    ]

    font_num = get_font(18, bold=True)
    font_c_title = get_font(18, bold=True)
    font_c_desc = get_font(15, bold=False)

    for i, (num, title, desc) in enumerate(clips):
        col = i // 6
        row = i % 6
        x = 60 + col * 590
        y = 155 + row * 82

        # Card box
        draw.rounded_rectangle([x, y, x + 560, y + 68], radius=6, fill=(28, 32, 44, 255), outline=(45, 52, 70, 255))
        # Number pill
        draw.rounded_rectangle([x + 12, y + 12, x + 50, y + 54], radius=4, fill=(255, 222, 0, 255))
        draw.text((x + 20, y + 22), num, font=font_num, fill=(15, 15, 20, 255))
        # Text
        draw.text((x + 65, y + 14), title, font=font_c_title, fill=(255, 255, 255, 255))
        draw.text((x + 65, y + 38), desc, font=font_c_desc, fill=(160, 175, 195, 255))

    # Bottom bar
    draw.rounded_rectangle([60, 655, W - 60, 700], radius=6, fill=(35, 40, 55, 255))
    font_bar = get_font(18, bold=True)
    draw.text((120, 666), "Each Clip Includes: MP4 Video + Cover JPG + Copy-Paste Post Kit (.txt & .json)", font=font_bar, fill=(255, 222, 0, 255))

    out_file = OUT_DIR / "gumroad_slide_whats_inside.png"
    im.convert("RGB").save(out_file, "PNG", quality=95)
    print(" Created:", out_file.name)

def create_slide_layout_demo():
    """1280x720 Carousel Slide 3: Layout breakdown."""
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (18, 20, 28, 255))
    draw = ImageDraw.Draw(im)

    draw.rectangle([0, 0, W, 6], fill=(255, 222, 0, 255))
    font_h = get_font(42, bold=True)
    draw.text((60, 45), "ENGINEERED FOR MAXIMUM RETENTION", font=font_h, fill=(255, 255, 255, 255))
    font_sub = get_font(20, bold=False)
    draw.text((60, 105), "Proven 5-Layer Layout Designed Specifically for YouTube Shorts & TikTok", font=font_sub, fill=(180, 190, 210, 255))

    # Left: Vertical sample frame preview
    sample_p = OUTPUT_VIDS / "dylan-mission1-diner-heist.jpg"
    if sample_p.exists():
        sp = Image.open(sample_p).convert("RGBA")
        sp = sp.resize((290, 515), Image.Resampling.LANCZOS)
        phone = Image.new("RGBA", (302, 527), (40, 45, 60, 255))
        phone.paste(sp, (6, 6))
        im.paste(phone, (60, 150), phone)

    # Right: 5 Layers explained with callouts
    layers = [
        ("Layer 1: Free-Floating Hook Title", "Centered at top on blurred background. Stops the scroll in the first 2 seconds."),
        ("Layer 2: Dylan Page Dual Booth", "1040x540 crop of the streamer setup upscaled with AMD FidelityFX CAS."),
        ("Layer 3: Centered Dynamic Subtitles", "3-word rapid cadence with bright yellow active highlighting (#FFDE00)."),
        ("Layer 4: Widescreen Gameplay Panel", "1040x840 rectangular format preserving the full scene action & HUD elements."),
        ("Layer 5: Broadcast EBU R128 Audio", "Speech-normalized (-14 LUFS) so dialogue is loud and crisp across mobile speakers."),
    ]

    font_l_title = get_font(20, bold=True)
    font_l_desc = get_font(16, bold=False)

    for i, (title, desc) in enumerate(layers):
        y = 160 + i * 98
        draw.rounded_rectangle([400, y, W - 60, y + 80], radius=8, fill=(26, 30, 42, 255), outline=(48, 56, 75, 255))
        draw.ellipse([420, y + 25, 450, y + 55], fill=(255, 222, 0, 255))
        font_num = get_font(18, bold=True)
        draw.text((430, y + 29), str(i + 1), font=font_num, fill=(15, 15, 20, 255))
        draw.text((465, y + 16), title, font=font_l_title, fill=(255, 255, 255, 255))
        draw.text((465, y + 44), desc, font=font_l_desc, fill=(160, 175, 195, 255))

    out_file = OUT_DIR / "gumroad_slide_layout_demo.png"
    im.convert("RGB").save(out_file, "PNG", quality=95)
    print(" Created:", out_file.name)

if __name__ == "__main__":
    create_main_cover()
    create_square_thumbnail()
    create_slide_whats_inside()
    create_slide_layout_demo()
    print("\n All Gumroad visual assets successfully generated in:")
    print(" ", OUT_DIR)
