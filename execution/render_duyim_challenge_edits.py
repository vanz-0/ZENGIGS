import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_music_climax_template import AUDIO_MASTER, FFMPEG, TMP_DIR, create_text_pill_png

OUT_DIR = Path("output/campaign_music_promo")
OUT_DIR.mkdir(parents=True, exist_ok=True)
PEAKS_DIR = Path(".tmp/music_promo/duyim_peaks")


def render_multi_segment_challenge(
    slug: str,
    title: str,
    buildup_segments: list[tuple[str, float, float]],
    climax_segments: list[tuple[str, float, float]],
    slowmo_factor: float = 1.6,
    pill_text: str = "Game of the Year!!",
    pill_emojis: str = "💀🤯",
    snap_d: float = 0.08,
) -> bool:
    """
    Concatenate clean buildup segments totaling ~19.0s, snap dark at beat_time,
    then play climax segments in high-contrast B&W slow-mo totaling 8.0s (27.0s exact).
    """
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    pill_png = TMP_DIR / f"{slug}_pill.png"
    create_text_pill_png(pill_png, text=pill_text, emojis=pill_emojis)

    # Deduplicate input file paths
    all_segs = buildup_segments + climax_segments
    unique_files = []
    for fname, _, _ in all_segs:
        fpath = str(PEAKS_DIR / fname)
        if fpath not in unique_files:
            unique_files.append(fpath)

    buildup_dur = round(sum(e - s for _, s, e in buildup_segments), 3)
    climax_src_dur = round(sum(e - s for _, s, e in climax_segments), 3)
    climax_out_dur = round(climax_src_dur * slowmo_factor, 3)
    total_dur = round(buildup_dur + climax_out_dur, 3)

    # Build FFmpeg inputs: unique peak clips + audio + pill PNG
    cmd = [FFMPEG, "-y"]
    for uf in unique_files:
        cmd.extend(["-i", uf])
    audio_idx = len(unique_files)
    pill_idx = len(unique_files) + 1
    cmd.extend(["-i", AUDIO_MASTER, "-i", str(pill_png)])

    filters = []
    b_labels = []
    for i, (fname, st, en) in enumerate(buildup_segments):
        src_idx = unique_files.index(str(PEAKS_DIR / fname))
        lbl = f"b{i}"
        filters.append(f"[{src_idx}:v]trim=start={st}:end={en},setpts=PTS-STARTPTS,fps=30[{lbl}]")
        b_labels.append(f"[{lbl}]")

    c_labels = []
    for i, (fname, st, en) in enumerate(climax_segments):
        src_idx = unique_files.index(str(PEAKS_DIR / fname))
        lbl = f"c{i}"
        filters.append(f"[{src_idx}:v]trim=start={st}:end={en},setpts=PTS-STARTPTS,fps=30[{lbl}]")
        c_labels.append(f"[{lbl}]")

    # Join buildup -> fade dark out at end
    fade_out_st = round(max(0.0, buildup_dur - snap_d), 3)
    filters.append(
        f"{''.join(b_labels)}concat=n={len(b_labels)}:v=1:a=0,"
        f"fade=type=out:start_time={fade_out_st}:duration={snap_d}:color=black[p_build]"
    )

    # Join climax -> slowmo -> B&W -> fade dark in at start
    filters.append(
        f"{''.join(c_labels)}concat=n={len(c_labels)}:v=1:a=0,"
        f"setpts={slowmo_factor}*(PTS-STARTPTS),"
        f"hue=s=0,eq=contrast=1.35:brightness=-0.04,"
        f"fade=type=in:start_time=0:duration={snap_d}:color=black[p_climax]"
    )

    # Combine buildup + climax -> split foreground square (1040x1040) & blurred background (1080x1920)
    # Use a slightly punched-in 960x960 center crop (x=480..1440, y=60..1020 on 1920x1080)
    # so corner creator badges / watermarks on the left/right edges are completely excluded.
    filters.append("[p_build][p_climax]concat=n=2:v=1:a=0[v_raw]")
    filters.append("[v_raw]split=2[fg_raw][bg_raw]")
    filters.append(
        "[bg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "boxblur=28:5,colorchannelmixer=rr=0.35:gg=0.35:bb=0.35[bg]"
    )
    filters.append("[fg_raw]scale=1920:1080,crop=960:960:480:60,scale=1040:1040[fg]")
    filters.append("[bg][fg]overlay=(W-w)/2:(H-h)/2[base]")
    filters.append(f"[base][{pill_idx}:v]overlay=(W-w)/2:305:enable='gte(t,{buildup_dur})'[v]")

    audio_fade_st = round(max(0.0, total_dur - 1.5), 3)
    filters.append(f"[{audio_idx}:a]atrim=0:{total_dur},afade=t=out:st={audio_fade_st}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]")

    filter_complex = ";".join(filters)
    cmd.extend([
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart",
        str(out_mp4),
    ])

    print(f"\n🎬 Rendering {slug}: buildup={buildup_dur}s, climax={climax_out_dur}s (x{slowmo_factor}), total={total_dur}s", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("❌ FFmpeg error:", res.stderr[-800:], flush=True)
        return False

    print(f"✅ Rendered {out_mp4.name} ({out_mp4.stat().st_size / (1024*1024):.2f} MB)", flush=True)

    # Thumbnail during B&W slow-mo climax with top pill visible
    thumb_ss = min(total_dur - 1.5, buildup_dur + 3.0)
    thumb_jpg = out_mp4.with_suffix(".jpg")
    subprocess.run([
        FFMPEG, "-y", "-ss", str(thumb_ss), "-i", str(out_mp4),
        "-vframes", "1", "-q:v", "2", "-update", "1", str(thumb_jpg)
    ], capture_output=True)

    # Post kit .txt
    txt_content = (
        f"CAMPAIGN: Mahaji, Xaiah & Ominousyl - “Things I Could've Said”\n"
        f"TITLE: {title}\n\n"
        f"SUGGESTED YOUTUBE SHORTS TITLE:\n"
        f"GTA 6 really is Game of the Year!! 💀🤯 #gta6 #shorts\n\n"
        f"CAPTION:\n"
        f"Wait for the beat drop at 0:19... 💀🤯 GTA 6 cannot come soon enough!\n"
        f"🎵 Audio: Mahaji, Xaiah & Ominousyl - Things I Could've Said (Official 2:34 mark)\n\n"
        f"REQUIRED AUDIO LINKS FOR POSTING:\n"
        f"- Instagram Audio: https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==\n"
        f"- TikTok Audio: https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/\n"
        f"- YouTube Shorts Audio: https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP\n\n"
        f"HASHTAGS:\n"
        f"#GTA6 #GTAVI #ThingsICouldveSaid #Mahaji #Xaiah #ViceCity #GTAEdits #Gaming #GameOfTheYear #Shorts #Viral\n"
    )
    out_mp4.with_suffix(".txt").write_text(txt_content, encoding="utf-8")

    # Metadata .json
    meta = {
        "id": slug,
        "title": title,
        "source_video": "https://www.youtube.com/watch?v=dUYIMa2ifWM",
        "duration_seconds": total_dur,
        "beat_drop_s": buildup_dur,
        "slowmo_factor": slowmo_factor,
        "top_overlay": f"{pill_text} {pill_emojis}",
        "buildup_segments": buildup_segments,
        "climax_segments": climax_segments,
        "cleaning_notes": "All streamer facecams, channel intro cards, external decals, and subtitle overlays removed.",
        "sound_urls": {
            "instagram": "https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==",
            "tiktok": "https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/",
            "youtube_shorts": "https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP",
        },
    }
    out_mp4.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return True


def main():
    EDITS = [
        {
            "slug": "things-duyim-01-chaos-climax",
            "title": "VICE CITY CHAOS & WASTED SKY LAUNCH (19S CLIMAX)",
            "buildup": [
                ("peak_01_intro.mp4", 0.5, 4.5),     # 4.0s: Boat cutting yacht wake
                ("peak_01_intro.mp4", 9.5, 13.5),    # 4.0s: Skydiving jet explosion
                ("peak_03_m180.mp4", 6.5, 10.0),     # 3.5s: Commercial airliner missile strike
                ("peak_07_m502.mp4", 18.0, 21.05),   # 3.05s: Boardwalk pier KO
                ("peak_09_m800.mp4", 6.2, 8.5),      # 2.3s: Packed Vice Beach walk
                ("peak_07_m502.mp4", 3.8, 5.95),     # 2.15s: Bicycle launched into sky -> 19.0s!
            ],
            "climax": [
                ("peak_07_m502.mp4", 5.95, 10.95),   # 5.0s * 1.6 = 8.0s: Flying slam -> WASTED B&W slow-mo
            ],
            "slowmo": 1.6,
        },
        {
            "slug": "things-duyim-02-lucia-reveal-climax",
            "title": "LEONIDA WTF TO LUCIA SUNLIGHT REVEAL (19S CLIMAX)",
            "buildup": [
                ("peak_03_m180.mp4", 19.5, 23.0),    # 3.5s: Truck wreck intersection
                ("peak_05_m393.mp4", 0.5, 3.5),      # 3.0s: Surf shop boardwalk brawl
                ("peak_09_m800.mp4", 10.0, 14.5),    # 4.5s: Petting parade cow in floral crown
                ("peak_06_m470.mp4", 17.2, 23.75),   # 6.55s: Sunset intersection street fight + KO
                ("peak_04_m338.mp4", 20.5, 21.95),   # 1.45s: Lucia on prison phone -> 19.0s!
            ],
            "climax": [
                ("peak_04_m338.mp4", 28.0, 31.5),    # 3.5s * 2.286 = 8.0s: Bright sunlight -> Lucia prison gate reveal!
            ],
            "slowmo": 2.286,
        },
        {
            "slug": "things-duyim-03-vice-chaos-climax",
            "title": "SWAMP MYSTERY, SUNSET DRIFT & SNIPER CHAOS (19S CLIMAX)",
            "buildup": [
                ("peak_06_m470.mp4", 7.0, 10.5),     # 3.5s: Golden hour El Camino drift
                ("peak_03_m180.mp4", 11.0, 13.5),    # 2.5s: Downtown pickup mayhem
                ("peak_01_intro.mp4", 18.2, 25.75),  # 7.55s: Swamp exploration -> binoculars -> Swamp Monster
                ("peak_09_m800.mp4", 14.5, 17.5),    # 3.0s: Parade cow wide shot
                ("peak_08_m634.mp4", 0.0, 2.45),     # 2.45s: Sniper scope aimed on pier party -> 19.0s!
            ],
            "climax": [
                ("peak_08_m634.mp4", 2.45, 5.65),    # 3.2s: Pier chaos -> WASTED (stops cleanly before streamer cam at 6s)
                ("peak_03_m180.mp4", 8.2, 10.0),     # 1.8s: Mid-air airliner fireball -> 5.0s * 1.6 = 8.0s!
            ],
            "slowmo": 1.6,
        },
    ]

    ok_count = 0
    for e in EDITS:
        ok = render_multi_segment_challenge(
            slug=e["slug"],
            title=e["title"],
            buildup_segments=e["buildup"],
            climax_segments=e["climax"],
            slowmo_factor=e["slowmo"],
        )
        if ok:
            ok_count += 1
    print(f"\n🏁 Finished {ok_count}/{len(EDITS)} edits.")


if __name__ == "__main__":
    main()
