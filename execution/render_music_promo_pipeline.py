import os
import sys
import argparse
import subprocess
import json
from pathlib import Path
import yt_dlp

FFMPEG = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffmpeg.exe'
FFPROBE = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffprobe.exe'
AUDIO_MASTER = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/assets/music_promo/things_i_couldve_said_2m34s.wav')
BASE_OUT = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/output/campaign_music_promo')
TMP_DIR = Path('.tmp/music_promo')

BASE_OUT.mkdir(parents=True, exist_ok=True)
TMP_DIR.mkdir(parents=True, exist_ok=True)

ffmpeg_dir = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin'
os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')

# Curated Top 10 Trending GTA Concepts for "Things I Could've Said"
CONCEPTS = [
    {
        'id': 'things-01-vice-city-sunset',
        'title': 'VICE CITY SUNSET',
        'hook': 'VICE CITY AT SUNSET IS ART',
        'vid': 'QdBZY2fkU-0',  # Official GTA 6 Trailer 1
        'start_s': 2,
        'dur': 26,
        'style': 'full_bleed',
        'theme': 'Vice City aesthetic & golden hour vibes'
    },
    {
        'id': 'things-02-lucia-jason-trust',
        'title': 'LUCIA & JASON: TRUST',
        'hook': 'THE ONLY WAY WE GET THROUGH THIS',
        'vid': 'QdBZY2fkU-0',
        'start_s': 12,
        'dur': 28,
        'style': 'full_bleed',
        'theme': 'Emotional character storyline & loyalty'
    },
    {
        'id': 'things-03-neon-night-drive',
        'title': 'VICE CITY NIGHT DRIVE',
        'hook': 'LATE NIGHT DRIVES IN VICE CITY',
        'vid': '0ron1ooseGo',  # Vice City Night 4K
        'start_s': 45,
        'dur': 27,
        'style': 'full_bleed',
        'theme': 'Atmospheric neon city reflections & rain'
    },
    {
        'id': 'things-04-highway-getaway',
        'title': 'HIGHWAY SUNSET GETAWAY',
        'hook': 'WE WERE NEVER MEANT TO STAY',
        'vid': 'QdBZY2fkU-0',
        'start_s': 55,
        'dur': 26,
        'style': 'full_bleed',
        'theme': 'Cinematic highway escape & ocean breezes'
    },
    {
        'id': 'things-05-supercar-sunset-drift',
        'title': 'SUPERCAR VICE BEACH DRIFT',
        'hook': 'VICE CITY IN 4K LOOKS UNREAL',
        'vid': 'sxgnwSdmMbI',  # Supercar Vice City 4K
        'start_s': 15,
        'dur': 25,
        'style': 'full_bleed',
        'theme': 'Exotic sports car handling in golden light'
    },
    {
        'id': 'things-06-gta-nostalgia-evolution',
        'title': 'GTA 4 TO GTA 6 NOSTALGIA',
        'hook': 'HOW FAR GRAND THEFT AUTO HAS COME',
        'vid': 'VQDyz0_U1lc',  # 4K Comparison & Evolution
        'start_s': 10,
        'dur': 28,
        'style': 'full_bleed',
        'theme': 'Nostalgic reflection across the franchise'
    },
    {
        'id': 'things-07-rooftop-skyline-view',
        'title': 'ROOFTOP OVERLOOK AT DUSK',
        'hook': 'THE ENTIRE CITY AT YOUR FEET',
        'vid': 'QdBZY2fkU-0',
        'start_s': 30,
        'dur': 26,
        'style': 'full_bleed',
        'theme': 'Breathtaking urban scale and sunset gradients'
    },
    {
        'id': 'things-08-lucia-solitary-reflection',
        'title': 'LUCIA MEMORIES OF VICE CITY',
        'hook': 'THINGS IN MY MIND THAT I COULD HAVE SAID',
        'vid': 'QdBZY2fkU-0',
        'start_s': 0,
        'dur': 25,
        'style': 'full_bleed',
        'theme': 'Poignant introspective moments matching song lyrics'
    },
    {
        'id': 'things-09-ocean-drive-lowriders',
        'title': 'OCEAN DRIVE CULTURE',
        'hook': 'VICE CITY NIGHTLIFE IS ALIVE',
        'vid': 'QdBZY2fkU-0',
        'start_s': 40,
        'dur': 27,
        'style': 'full_bleed',
        'theme': 'Iconic South Beach lowrider energy'
    },
    {
        'id': 'things-10-overseas-highway-horizon',
        'title': 'DRIVING INTO THE HORIZON',
        'hook': 'UNTIL WE MEET AGAIN',
        'vid': 'QdBZY2fkU-0',
        'start_s': 64,
        'dur': 30,
        'style': 'full_bleed',
        'theme': 'Climactic emotional driving into the infinite sunset'
    }
]

def render_concept(clip, out_dir):
    clip_id = clip['id']
    hook = clip['hook']
    vid = clip['vid']
    start_s = clip['start_s']
    dur = clip['dur']
    end_s = start_s + dur

    mp4_out = out_dir / f"{clip_id}.mp4"
    jpg_out = out_dir / f"{clip_id}.jpg"
    txt_out = out_dir / f"{clip_id}.txt"
    json_out = out_dir / f"{clip_id}.json"

    if mp4_out.exists() and mp4_out.stat().st_size > 2_000_000:
        print(f"⏩ Already rendered: {clip_id}")
        return True

    raw_path = TMP_DIR / f"raw_{clip_id}.mp4"

    print(f"\n{'='*60}")
    print(f"🎬 Processing Music Promo: {clip_id} ({dur}s)")
    print(f"🎵 Audio: Mahaji, Xaiah - 'Things I Could've Said' [2:34 mark]")
    print(f"{'='*60}")

    # 1. Download video slice
    if not raw_path.exists() or raw_path.stat().st_size < 50_000:
        ydl_opts = {
            'ffmpeg_location': ffmpeg_dir,
            'cookiefile': 'cookies.txt' if os.path.exists('cookies.txt') else None,
            'js_runtimes': {'node': {'path': r'C:\Program Files\nodejs\node.exe'}},
            'format': 'bestvideo[height<=1080][ext=mp4]/best[height<=1080][ext=mp4]/best',
            'download_ranges': yt_dlp.utils.download_range_func(None, [(start_s, end_s)]),
            'force_keyframes_at_cuts': True,
            'outtmpl': str(raw_path),
            'quiet': False
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([f'https://www.youtube.com/watch?v={vid}'])
        except Exception as e:
            print(f"❌ Download error for {clip_id}: {e}")
            return False

    if not raw_path.exists() or raw_path.stat().st_size < 50_000:
        print(f"❌ Raw download missing for {clip_id}")
        return False

    # 2. Build Filtergraph:
    # Full bleed 1080x1920 center crop + cinematic color grading + subtle text hook
    hook_safe = hook.replace("'", "\\'")
    
    # Visual filter: scale & crop to full bleed 1080x1920 vertical
    filter_complex = (
        f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"eq=contrast=1.05:saturation=1.12[graded];"
        f"[graded]drawtext=text='{hook_safe}':font='Arial':fontsize=52:fontcolor=white:"
        f"box=1:boxcolor=black@0.65:boxborderw=18:x=(w-text_w)/2:y=1540[v];"
        f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[aout]"
    )

    cmd = [
        FFMPEG, '-y',
        '-i', str(raw_path),
        '-i', str(AUDIO_MASTER),
        '-t', str(dur),
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '[aout]',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
        '-c:a', 'aac', '-b:a', '256k',
        '-movflags', '+faststart',
        str(mp4_out)
    ]

    print("🔧 Rendering cinematic vertical edit with 2:34 audio...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"❌ FFmpeg error: {res.stderr[-500:]}")
        return False

    print(f"✅ RENDER SUCCESS: {mp4_out.name} ({mp4_out.stat().st_size // 1024 // 1024} MB)")

    # 3. Generate thumbnail at 4s
    subprocess.run([
        FFMPEG, '-y', '-ss', '00:00:04', '-i', str(mp4_out),
        '-vframes', '1', '-q:v', '2', '-update', '1', str(jpg_out)
    ], capture_output=True)

    # 4. Write post kit with required campaign sound links
    txt_content = (
        f"CAMPAIGN: Mahaji, Xaiah & Ominousyl - “Things I Could've Said”\n"
        f"TITLE: {clip['title']}\n\n"
        f"CAPTION:\n"
        f"Things in my mind that I could have said... 🌴💔 Waiting for GTA 6 feels like a lifetime.\n"
        f"🎵 Audio: Mahaji, Xaiah & Ominousyl - Things I Could've Said (Official 2:34 mark)\n\n"
        f"REQUIRED AUDIO LINKS FOR POSTING:\n"
        f"- Instagram Audio: https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==\n"
        f"- TikTok Audio: https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/\n"
        f"- YouTube Shorts Audio: https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP\n\n"
        f"HASHTAGS:\n"
        f"#GTA6 #GTAVI #ThingsICouldveSaid #Mahaji #Xaiah #ViceCity #GTAEdits #Gaming #GTA6Trailer #Shorts #Viral\n"
    )
    txt_out.write_text(txt_content, encoding='utf-8')

    meta = {
        'id': clip_id,
        'title': clip['title'],
        'hook': hook,
        'duration_seconds': dur,
        'song': "Things I Could've Said",
        'artists': 'Mahaji, Xaiah & Ominousyl',
        'mandatory_audio_start_timestamp': '02:34.000',
        'sound_urls': {
            'instagram': 'https://www.instagram.com/reels/audio/1081296001336977?dlrf=MXNiNmR4b2xsdGJhaQ==',
            'tiktok': 'https://www.tiktok.com/t/ZT9y5te4Gbwdh-5UfSW/',
            'youtube_shorts': 'https://youtube.com/source/G1WU1BRIUAQ/shorts?si=nvW9lQQI81n0kDxP'
        }
    }
    json_out.write_text(json.dumps(meta, indent=2), encoding='utf-8')

    # 5. Clean up raw slice
    try:
        raw_path.unlink()
    except Exception:
        pass

    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=10)
    parser.add_argument('--clip-id', type=str, default=None)
    args = parser.parse_args()

    clips = CONCEPTS
    if args.clip_id:
        clips = [c for c in CONCEPTS if c['id'] == args.clip_id]

    clips = clips[:args.limit]
    print(f"🚀 Launching Music Promo Pipeline ({len(clips)} clips)")

    done, failed = 0, 0
    for c in clips:
        ok = render_concept(c, BASE_OUT)
        if ok:
            done += 1
        else:
            failed += 1

    print(f"\n🏁 Finished: {done} rendered, {failed} failed.")

if __name__ == '__main__':
    main()
