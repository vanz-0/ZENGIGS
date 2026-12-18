import os
import sys
import argparse
import subprocess
import json
from pathlib import Path
import yt_dlp

FFMPEG = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffmpeg.exe'
OVERLAY_VIDEO = '.tmp/Vavada notification overlay v2 (green screen).mp4'
BASE_OUT = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/output/vavada')
TMP_DIR = Path('.tmp')
TMP_DIR.mkdir(parents=True, exist_ok=True)

ffmpeg_dir = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin'
os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')

# Curated 15 clips per creator (45 total)
CAMPAIGN_DATA = {
    'jynxzi': {
        'video_id': 'k3esjgmbphQ',
        'creator': 'Jynxzi',
        'clips': [
            {'id': 'jynxzi-01-holy-slop', 'start_s': 980, 'dur': 52, 'hook': 'JYNXZI FIRST TIME ON GTA 6'},
            {'id': 'jynxzi-02-run-for-your-life', 'start_s': 1460, 'dur': 52, 'hook': 'JYNXZI GETS CHASED IN GTA 6'},
            {'id': 'jynxzi-03-got-all-the-loot', 'start_s': 2820, 'dur': 52, 'hook': 'JYNXZI CRAZY HEIST GETAWAY'},
            {'id': 'jynxzi-04-shut-up-chat', 'start_s': 5480, 'dur': 52, 'hook': 'JYNXZI VS GTA 6 POLICE'},
            {'id': 'jynxzi-05-look-what-i-got', 'start_s': 7260, 'dur': 52, 'hook': 'JYNXZI UNLOCKS RARE WEAPON'},
            {'id': 'jynxzi-06-miami-night-crash', 'start_s': 8120, 'dur': 52, 'hook': 'VICE CITY AT NIGHT IS INSANE'},
            {'id': 'jynxzi-07-oh-no-no-no', 'start_s': 8500, 'dur': 52, 'hook': 'JYNXZI GREATEST GTA 6 FAIL'},
            {'id': 'jynxzi-08-dexter-realization', 'start_s': 10000, 'dur': 52, 'hook': 'JYNXZI MEETS GTA 6 NPC'},
            {'id': 'jynxzi-09-jason-bleeding-panic', 'start_s': 13380, 'dur': 52, 'hook': 'JASON ALMOST DIED IN GTA 6'},
            {'id': 'jynxzi-10-what-am-i-doing', 'start_s': 14320, 'dur': 52, 'hook': 'JYNXZI LOSES HIS MIND IN GTA 6'},
            {'id': 'jynxzi-11-uber-driver-moment', 'start_s': 14760, 'dur': 52, 'hook': 'JYNXZI HIJACKS AN UBER IN GTA 6'},
            {'id': 'jynxzi-12-breaking-up-plot', 'start_s': 17880, 'dur': 52, 'hook': 'LUCIA DUMPED JASON IN GTA 6'},
            {'id': 'jynxzi-13-vice-city-dj', 'start_s': 18840, 'dur': 52, 'hook': 'JYNXZI IN THE VICE CITY CLUB'},
            {'id': 'jynxzi-14-six-munchkins-rage', 'start_s': 25920, 'dur': 52, 'hook': 'JYNXZI FAST FOOD RUN GONE WRONG'},
            {'id': 'jynxzi-15-ten-streams-climax', 'start_s': 27920, 'dur': 52, 'hook': 'JYNXZI BEATS GTA 6 MISSION'},
        ]
    },
    'kai_cenat': {
        'video_id': 'dSDUAAr-w_g',
        'creator': 'Kai Cenat',
        'clips': [
            {'id': 'kai-01-texas-money-slick', 'start_s': 1440, 'dur': 52, 'hook': 'KAI CENAT HIGH ROLLER IN GTA 6'},
            {'id': 'kai-02-d-in-the-chat', 'start_s': 6280, 'dur': 52, 'hook': 'KAI CENAT CHAT WENT CRAZY'},
            {'id': 'kai-03-chat-go-explore', 'start_s': 6720, 'dur': 52, 'hook': 'KAI FINDS SECRET GTA 6 AREA'},
            {'id': 'kai-04-how-much-money', 'start_s': 7140, 'dur': 52, 'hook': 'KAI CENAT COUNTS GTA 6 CASH'},
            {'id': 'kai-05-yall-saw-that', 'start_s': 7860, 'dur': 52, 'hook': 'KAI CENAT IMPOSSIBLE STUNT'},
            {'id': 'kai-06-totally-what-moment', 'start_s': 8740, 'dur': 52, 'hook': 'KAI CENAT CANNOT BELIEVE THIS'},
            {'id': 'kai-07-put-all-money-in', 'start_s': 9320, 'dur': 52, 'hook': 'KAI BETS EVERYTHING IN GTA 6'},
            {'id': 'kai-08-apb-police-chase', 'start_s': 11200, 'dur': 52, 'hook': 'KAI CENAT 5 STAR WANTED LEVEL'},
            {'id': 'kai-09-screaming-reaction', 'start_s': 14920, 'dur': 52, 'hook': 'KAI CENAT FUNNIEST GTA 6 SCREAM'},
            {'id': 'kai-10-dealing-with-cops', 'start_s': 20200, 'dur': 52, 'hook': 'KAI CENAT VS ARMY IN GTA 6'},
            {'id': 'kai-11-reading-youtube-chat', 'start_s': 22460, 'dur': 52, 'hook': 'KAI CENAT CLUTCHES GTA 6 HEIST'},
            {'id': 'kai-12-change-of-plans', 'start_s': 24960, 'dur': 52, 'hook': 'KAI CENAT MISSION GOES WRONG'},
            {'id': 'kai-13-telling-you-right-now', 'start_s': 25440, 'dur': 52, 'hook': 'KAI CENAT FINAL BOSS FIGHT'},
            {'id': 'kai-14-we-need-a-dlc', 'start_s': 25900, 'dur': 52, 'hook': 'KAI CENAT DEMANDS GTA 6 DLC'},
            {'id': 'kai-15-beating-gta6-finale', 'start_s': 26260, 'dur': 52, 'hook': 'KAI CENAT BEATS GTA 6 FINALE'},
        ]
    },
    'peanut': {
        'video_id': 'Y7PPzKj6kTQ',
        'creator': 'TheBurntPeanut',
        'clips': [
            {'id': 'peanut-01-thank-you-finally', 'start_s': 2560, 'dur': 52, 'hook': 'PEANUT FINALLY BEATS THE COPS'},
            {'id': 'peanut-02-oh-my-god-no-way', 'start_s': 4240, 'dur': 52, 'hook': 'PEANUT BIGGEST GTA 6 PLOT TWIST'},
            {'id': 'peanut-03-dylan-spam-panic', 'start_s': 8540, 'dur': 52, 'hook': 'PEANUT PANICS IN VICE CITY'},
            {'id': 'peanut-04-drama-bank-heist', 'start_s': 9080, 'dur': 52, 'hook': 'PEANUT ROBBERY GONE WRONG'},
            {'id': 'peanut-05-clothes-in-my-car', 'start_s': 9580, 'dur': 52, 'hook': 'PEANUT LOSES HIS DISGUISE'},
            {'id': 'peanut-06-back-of-the-store', 'start_s': 10920, 'dur': 52, 'hook': 'PEANUT AMBUSHED IN GTA 6'},
            {'id': 'peanut-07-do-not-move-standoff', 'start_s': 13240, 'dur': 52, 'hook': 'PEANUT HELD AT GUNPOINT'},
            {'id': 'peanut-08-seeing-the-purple', 'start_s': 14720, 'dur': 52, 'hook': 'PEANUT FINDS SECRET MISSION'},
            {'id': 'peanut-09-not-too-savvy', 'start_s': 16060, 'dur': 52, 'hook': 'PEANUT ATTEMPTS 200 IQ ESCAPE'},
            {'id': 'peanut-10-what-does-game-want', 'start_s': 16320, 'dur': 52, 'hook': 'PEANUT RAGE QUITS GTA 6'},
            {'id': 'peanut-11-oh-my-goodness', 'start_s': 16900, 'dur': 52, 'hook': 'PEANUT WITNESSES CRAZY ACCIDENT'},
            {'id': 'peanut-12-suspect-on-foot', 'start_s': 18240, 'dur': 52, 'hook': 'PEANUT CAR BLOWS UP IN GTA 6'},
            {'id': 'peanut-13-flirt-hold-on', 'start_s': 26740, 'dur': 52, 'hook': 'PEANUT TRIES RIZZN IN GTA 6'},
            {'id': 'peanut-14-drop-location-run', 'start_s': 28520, 'dur': 52, 'hook': 'PEANUT CLUTCH AIR DROP GETAWAY'},
            {'id': 'peanut-15-goodnight-vice-city', 'start_s': 33520, 'dur': 52, 'hook': 'PEANUT SURVIVES VICE CITY'},
        ]
    }
}

def render_clip(clip_data, vid, creator, out_folder):
    clip_id = clip_data['id']
    start_s = clip_data['start_s']
    dur = clip_data['dur']
    end_s = start_s + dur
    hook = clip_data['hook']
    
    mp4_out = out_folder / f"{clip_id}.mp4"
    jpg_out = out_folder / f"{clip_id}.jpg"
    txt_out = out_folder / f"{clip_id}.txt"
    json_out = out_folder / f"{clip_id}.json"
    
    if mp4_out.exists() and mp4_out.stat().st_size > 5000000:
        print(f"⏩ Already rendered: {clip_id}")
        return True
        
    raw_path = TMP_DIR / f"vavada_raw_{clip_id}.mp4"
    
    print(f"\n🎬 Downloading slice: {clip_id} ({start_s}s - {end_s}s)")
    ydl_opts = {
        'ffmpeg_location': ffmpeg_dir,
        'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best',
        'download_ranges': yt_dlp.utils.download_range_func(None, [(start_s, end_s)]),
        'force_keyframes_at_cuts': True,
        'outtmpl': str(raw_path),
        'quiet': True
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f'https://www.youtube.com/watch?v={vid}'])
    except Exception as e:
        print(f"Download failed for {clip_id}: {e}")
        return False
        
    if not raw_path.exists() or raw_path.stat().st_size < 50000:
        print(f"Raw slice missing or truncated for {clip_id}")
        return False
        
    print(f"🎨 Rendering Vavada-compliant vertical layout for {clip_id}...")
    hook_drawtext = (
        f"drawtext=text='{hook}':"
        "font='Arial':fontsize=48:fontcolor=yellow:"
        "box=1:boxcolor=black@0.75:boxborderw=16:"
        "x=(w-text_w)/2:y=530"
    )
    
    filter_complex = (
        '[0:v]split=2[fg][bg];'
        '[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=22:5,colorchannelmixer=aa=1.0:rr=0.45:gg=0.45:bb=0.45[bg_dim];'
        '[fg]scale=1040:585[fg_scaled];'
        '[bg_dim][fg_scaled]overlay=(W-w)/2:(H-h)/2[base];'
        f'[base]{hook_drawtext}[with_hook];'
        '[1:v]colorkey=0x00AE3C:0.25:0.1[vavada_keyed];'
        '[with_hook][vavada_keyed]overlay=0:0[v]'
    )
    
    cmd = [
        FFMPEG, '-y',
        '-i', str(raw_path),
        '-i', OVERLAY_VIDEO,
        '-t', str(dur),
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '0:a?',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
        '-c:a', 'aac', '-b:a', '192k',
        str(mp4_out)
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"✅ RENDER SUCCESS: {clip_id}.mp4")
        # Thumbnail
        subprocess.run([
            FFMPEG, '-y', '-ss', '00:00:04', '-i', str(mp4_out),
            '-vframes', '1', '-q:v', '2', str(jpg_out)
        ], capture_output=True)
        
        # Post kit
        txt_out.write_text(
            f"TITLE: {hook} | GTA 6\n\n"
            f"CAPTION:\n{creator} experiences the most insane moment in GTA 6! Drop a like and follow for more GTA 6 clips. #GTA6 #GTA #Vavada #Gaming #Shorts #Viral\n\n"
            f"HASHTAGS:\n#GTA6 #GTA #Vavada #Gaming #Shorts #Viral #Gamer #ViceCity\n",
            encoding='utf-8'
        )
        
        # Metadata
        json_out.write_text(
            json.dumps({
                "id": clip_id,
                "creator": creator,
                "video_id": vid,
                "start_s": start_s,
                "dur": dur,
                "hook": hook,
                "campaign": "GTA VI VAVADA [LOGO CAMPAIGN]",
                "overlay": "Vavada notification (green screen keyed)",
                "rules_compliant": True
            }, indent=2),
            encoding='utf-8'
        )
        
        # Cleanup raw slice to save disk space
        try:
            raw_path.unlink()
        except:
            pass
        return True
    else:
        print(f"❌ Render failed: {res.stderr[-250:]}")
        return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--streamer', choices=['jynxzi', 'kai_cenat', 'peanut', 'all'], default='all')
    parser.add_argument('--limit', type=int, default=15)
    parser.add_argument('--start-index', type=int, default=0)
    args = parser.parse_args()
    
    streamers = [args.streamer] if args.streamer != 'all' else ['jynxzi', 'kai_cenat', 'peanut']
    
    for s in streamers:
        info = CAMPAIGN_DATA[s]
        out_folder = BASE_OUT / s
        out_folder.mkdir(parents=True, exist_ok=True)
        print(f"\n=======================================================")
        print(f"🚀 Processing Streamer: {info['creator']} ({len(info['clips'])} clips)")
        print(f"=======================================================")
        
        clips_to_run = info['clips'][args.start_index : args.start_index + args.limit]
        for c in clips_to_run:
            render_clip(c, info['video_id'], info['creator'], out_folder)

if __name__ == '__main__':
    main()
