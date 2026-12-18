import os
import sys
import argparse
import subprocess
import json
import shutil
from pathlib import Path
import yt_dlp

FFMPEG = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffmpeg.exe'
BASE_OUT = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/output/campaign_45')
TMP_DIR = Path('.tmp')
TMP_DIR.mkdir(parents=True, exist_ok=True)

ffmpeg_dir = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin'
os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')

# ─────────────────────────────────────────────────────────────────
# LAYOUT SPECIFICATION:
# True Split Format (Streamer Facecam + Gameplay Separated)
# - NO LOGOS (Zero ClickUp, Zero Vavada, completely unbranded)
# - Vertical 1080x1920:
#     - Top (y=80 to y=800): Streamer facecam zoomed & centered (1080x720)
#     - Center (y=810): Bold yellow hook title badge (font=Arial, fontsize=52)
#     - Bottom (y=880 to y=1840): Gameplay action cropped & centered (1080x960)
# ─────────────────────────────────────────────────────────────────

# Per-creator facecam crops on normalized 1920x1080 source frame:
CREATOR_CONFIGS = {
    'kai_cenat': {
        'fc_crop': 'crop=392:220:0:432',
        'gp_crop': 'crop=1215:1080:392:0'
    },
    'jynxzi': {
        'fc_crop': 'crop=600:465:0:615',
        'gp_crop': 'crop=1215:1080:400:0'
    },
    'peanut': {
        'fc_crop': 'crop=320:375:320:615',
        'gp_crop': 'crop=1215:1080:400:0'
    }
}

CAMPAIGN_DATA = {
    'jynxzi': {
        'default_vid': 'k3esjgmbphQ',
        'creator': 'Jynxzi',
        'clips': [
            {'id': 'jynxzi-01-holy-slop',          'vid': 'k3esjgmbphQ', 'start_s': 980,   'dur': 52, 'hook': 'JYNXZI FIRST TIME ON GTA 6'},
            {'id': 'jynxzi-02-run-for-your-life',   'vid': 'k3esjgmbphQ', 'start_s': 1460,  'dur': 52, 'hook': 'JYNXZI GETS CHASED IN GTA 6'},
            {'id': 'jynxzi-03-got-all-the-loot',    'vid': 'k3esjgmbphQ', 'start_s': 2820,  'dur': 52, 'hook': 'JYNXZI CRAZY HEIST GETAWAY'},
            {'id': 'jynxzi-04-shut-up-chat',        'vid': 'k3esjgmbphQ', 'start_s': 5480,  'dur': 52, 'hook': 'JYNXZI VS GTA 6 POLICE'},
            {'id': 'jynxzi-05-look-what-i-got',     'vid': 'k3esjgmbphQ', 'start_s': 7260,  'dur': 52, 'hook': 'JYNXZI UNLOCKS RARE WEAPON'},
            {'id': 'jynxzi-06-miami-night-crash',   'vid': 'k3esjgmbphQ', 'start_s': 8120,  'dur': 52, 'hook': 'VICE CITY AT NIGHT IS INSANE'},
            {'id': 'jynxzi-07-oh-no-no-no',         'vid': 'k3esjgmbphQ', 'start_s': 8500,  'dur': 52, 'hook': 'JYNXZI GREATEST GTA 6 FAIL'},
            {'id': 'jynxzi-08-dexter-realization',  'vid': 'k3esjgmbphQ', 'start_s': 10000, 'dur': 52, 'hook': 'JYNXZI MEETS GTA 6 NPC'},
            {'id': 'jynxzi-09-jason-bleeding-panic','vid': 'k3esjgmbphQ', 'start_s': 13380, 'dur': 52, 'hook': 'JASON ALMOST DIED IN GTA 6'},
            {'id': 'jynxzi-10-what-am-i-doing',     'vid': 'k3esjgmbphQ', 'start_s': 14320, 'dur': 52, 'hook': 'JYNXZI LOSES HIS MIND IN GTA 6'},
            {'id': 'jynxzi-11-uber-driver-moment',  'vid': 'k3esjgmbphQ', 'start_s': 14760, 'dur': 52, 'hook': 'JYNXZI HIJACKS AN UBER IN GTA 6'},
            {'id': 'jynxzi-12-breaking-up-plot',    'vid': 'k3esjgmbphQ', 'start_s': 17880, 'dur': 52, 'hook': 'LUCIA DUMPED JASON IN GTA 6'},
            {'id': 'jynxzi-13-vice-city-dj',        'vid': 'k3esjgmbphQ', 'start_s': 18840, 'dur': 52, 'hook': 'JYNXZI IN THE VICE CITY CLUB'},
            {'id': 'jynxzi-14-six-munchkins-rage',  'vid': 'k3esjgmbphQ', 'start_s': 25920, 'dur': 52, 'hook': 'JYNXZI FAST FOOD RUN GONE WRONG'},
            {'id': 'jynxzi-15-ten-streams-climax',  'vid': 'k3esjgmbphQ', 'start_s': 27920, 'dur': 52, 'hook': 'JYNXZI BEATS GTA 6 MISSION'},
        ]
    },
    'kai_cenat': {
        'default_vid': 'dSDUAAr-w_g',
        'creator': 'Kai Cenat',
        'clips': [
            {'id': 'kai-01-texas-money-slick',      'vid': 'dSDUAAr-w_g', 'start_s': 1440,  'dur': 52, 'hook': 'KAI CENAT HIGH ROLLER IN GTA 6'},
            {'id': 'kai-02-d-in-the-chat',          'vid': 'dSDUAAr-w_g', 'start_s': 6280,  'dur': 52, 'hook': 'KAI CENAT CHAT WENT CRAZY'},
            {'id': 'kai-03-chat-go-explore',        'vid': 'dSDUAAr-w_g', 'start_s': 6720,  'dur': 52, 'hook': 'KAI FINDS SECRET GTA 6 AREA'},
            {'id': 'kai-04-how-much-money',         'vid': 'dSDUAAr-w_g', 'start_s': 7140,  'dur': 52, 'hook': 'KAI CENAT COUNTS GTA 6 CASH'},
            {'id': 'kai-05-yall-saw-that',          'vid': 'dSDUAAr-w_g', 'start_s': 7860,  'dur': 52, 'hook': 'KAI CENAT IMPOSSIBLE STUNT'},
            {'id': 'kai-06-totally-what-moment',    'vid': 'dSDUAAr-w_g', 'start_s': 8740,  'dur': 52, 'hook': 'KAI CENAT CANNOT BELIEVE THIS'},
            {'id': 'kai-07-put-all-money-in',       'vid': 'dSDUAAr-w_g', 'start_s': 9320,  'dur': 52, 'hook': 'KAI BETS EVERYTHING IN GTA 6'},
            {'id': 'kai-08-apb-police-chase',       'vid': 'dSDUAAr-w_g', 'start_s': 11200, 'dur': 52, 'hook': 'KAI CENAT 5 STAR WANTED LEVEL'},
            {'id': 'kai-09-screaming-reaction',     'vid': 'dSDUAAr-w_g', 'start_s': 14920, 'dur': 52, 'hook': 'KAI CENAT FUNNIEST GTA 6 SCREAM'},
            {'id': 'kai-10-dealing-with-cops',      'vid': 'dSDUAAr-w_g', 'start_s': 20200, 'dur': 52, 'hook': 'KAI CENAT VS ARMY IN GTA 6'},
            {'id': 'kai-11-reading-youtube-chat',   'vid': 'dSDUAAr-w_g', 'start_s': 22460, 'dur': 52, 'hook': 'KAI CENAT CLUTCHES GTA 6 HEIST'},
            {'id': 'kai-12-change-of-plans',        'vid': 'dSDUAAr-w_g', 'start_s': 24960, 'dur': 52, 'hook': 'KAI CENAT MISSION GOES WRONG'},
            {'id': 'kai-13-telling-you-right-now',  'vid': 'dSDUAAr-w_g', 'start_s': 25440, 'dur': 52, 'hook': 'KAI CENAT FINAL BOSS FIGHT'},
            {'id': 'kai-14-we-need-a-dlc',          'vid': 'dSDUAAr-w_g', 'start_s': 25900, 'dur': 52, 'hook': 'KAI CENAT DEMANDS GTA 6 DLC'},
            {'id': 'kai-15-beating-gta6-finale',    'vid': 'dSDUAAr-w_g', 'start_s': 26260, 'dur': 52, 'hook': 'KAI CENAT BEATS GTA 6 FINALE'},
        ]
    },
    'peanut': {
        'default_vid': 'Y7PPzKj6kTQ',
        'creator': 'TheBurntPeanut',
        'clips': [
            {'id': 'peanut-01-bigfoot-tree-crash',       'vid': 'MzVm5hIwjrc',  'start_s': 304,   'dur': 54, 'hook': 'CLOSE CALL IN GTA 6'},
            {'id': 'peanut-02-failed-screaming-meltdown','vid': 'jJE5MNmJ3pE',  'start_s': 2415,  'dur': 54, 'hook': 'PEANUT MISSION FAIL MELTDOWN'},
            {'id': 'peanut-03-what-did-i-say-shootout',  'vid': 'jJE5MNmJ3pE',  'start_s': 2235,  'dur': 54, 'hook': 'I TOLD YOU THIS WOULD HAPPEN'},
            {'id': 'peanut-04-flying-car-stunt-fail',    'vid': 'jJE5MNmJ3pE',  'start_s': 1095,  'dur': 54, 'hook': 'WHAT THE HELL JUST HAPPENED'},
            {'id': 'peanut-05-new-zealand-trees-crash',  'vid': '0C_LS2lUWdg',  'start_s': 405,   'dur': 54, 'hook': 'PEANUT DESTROYS CAR IN TREES'},
            {'id': 'peanut-06-run-over-in-lambo-laugh',  'vid': '0C_LS2lUWdg',  'start_s': 21075, 'dur': 54, 'hook': 'PEANUT CANNOT STOP LAUGHING'},
            {'id': 'peanut-07-lost-all-my-aura',         'vid': '0C_LS2lUWdg',  'start_s': 49760, 'dur': 54, 'hook': 'I LOST ALL MY AURA IN GTA 6'},
            {'id': 'peanut-08-twenty-hours-cool-car',    'vid': '0C_LS2lUWdg',  'start_s': 65110, 'dur': 54, 'hook': 'PEANUT FINALLY GETS A SUPERCAR'},
            {'id': 'peanut-09-punch-it-escape',          'vid': '0C_LS2lUWdg',  'start_s': 67890, 'dur': 54, 'hook': 'PEANUT POLICE ESCAPE GOES WRONG'},
            {'id': 'peanut-10-coming-right-at-us',       'vid': '0C_LS2lUWdg',  'start_s': 6865,  'dur': 54, 'hook': 'MOST CHAOTIC ACCIDENT IN GTA 6'},
            {'id': 'peanut-11-what-am-i-doing-wrong',    'vid': '0C_LS2lUWdg',  'start_s': 16150, 'dur': 54, 'hook': 'PEANUT FIGHTS GTA 6 NPC'},
            {'id': 'peanut-12-i-love-this-game-laugh',   'vid': '0C_LS2lUWdg',  'start_s': 18025, 'dur': 54, 'hook': 'PEANUT PURE JOY IN GTA 6'},
            {'id': 'peanut-13-new-car-screaming-laugh',  'vid': 'Y7PPzKj6kTQ',  'start_s': 8575,  'dur': 54, 'hook': 'PEANUT STEALS A BRAND NEW CAR'},
            {'id': 'peanut-14-car-is-known-run',         'vid': 'Y7PPzKj6kTQ',  'start_s': 9665,  'dur': 54, 'hook': 'MY CAR IS WANTED BY COPS'},
            {'id': 'peanut-15-helicopter-missiles-panic','vid': 'Y7PPzKj6kTQ',  'start_s': 20195, 'dur': 54, 'hook': 'PEANUT HUNTED BY ATTACK HELI'},
        ]
    }
}

def build_filter(hook, streamer_key):
    cfg = CREATOR_CONFIGS.get(streamer_key, CREATOR_CONFIGS['kai_cenat'])
    fc_crop = cfg['fc_crop']
    gp_crop = cfg['gp_crop']
    hook_safe = hook.replace("'", "\\'")

    filter_complex = (
        '[0:v]scale=1920:1080[src_hd];'
        f'[src_hd]split=2[gp_raw][fc_raw];'
        f'[fc_raw]{fc_crop},scale=1080:720:force_original_aspect_ratio=increase,crop=1080:720[fc];'
        f'[gp_raw]{gp_crop},scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[gp];'
        'color=black:s=1080x1920:r=60[canvas];'
        '[canvas][fc]overlay=0:80[with_fc];'
        '[with_fc][gp]overlay=0:880[with_gp];'
        f"[with_gp]drawtext=text='{hook_safe}':font='Arial':fontsize=52:fontcolor=yellow:"
        f"box=1:boxcolor=black@0.85:boxborderw=18:x=(w-text_w)/2:y=810[v]"
    )
    return filter_complex

def render_clip(clip_data, creator_key, creator_name, out_folder):
    clip_id = clip_data['id']
    vid     = clip_data['vid']
    start_s = clip_data['start_s']
    dur     = clip_data['dur']
    end_s   = start_s + dur
    hook    = clip_data['hook']

    mp4_out  = out_folder / f"{clip_id}.mp4"
    jpg_out  = out_folder / f"{clip_id}.jpg"
    txt_out  = out_folder / f"{clip_id}.txt"
    json_out = out_folder / f"{clip_id}.json"

    # Skip if already rendered and healthy (>3 MB)
    if mp4_out.exists() and mp4_out.stat().st_size > 3_000_000:
        print(f"⏩ Already rendered: {clip_id} ({mp4_out.stat().st_size // 1024 // 1024} MB)")
        return True

    raw_path = TMP_DIR / f"raw_cut_{clip_id}.mp4"

    print(f"\n{'='*55}")
    print(f"🎬 {clip_id}  [{start_s}s–{end_s}s] | Split Layout (NO LOGOS)")
    print(f"{'='*55}")

    # 1. Download raw clip slice
    if raw_path.exists() and raw_path.stat().st_size > 50_000:
        print(f"📦 Raw clip cached: {raw_path}")
    else:
        ydl_opts = {
            'ffmpeg_location': ffmpeg_dir,
            'cookiefile': 'cookies.txt' if os.path.exists('cookies.txt') else None,
            'js_runtimes': {'node': {'path': r'C:\Program Files\nodejs\node.exe'}},
            'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best',
            'download_ranges': yt_dlp.utils.download_range_func(None, [(start_s, end_s)]),
            'force_keyframes_at_cuts': True,
            'outtmpl': str(raw_path),
            'quiet': False,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([f'https://www.youtube.com/watch?v={vid}'])
        except Exception as e:
            print(f"❌ Download error for {clip_id}: {e}")
            return False

    if not raw_path.exists() or raw_path.stat().st_size < 50_000:
        print(f"❌ Raw download failed or file empty for {clip_id}")
        return False

    # 2. Build FFmpeg filter
    filter_complex = build_filter(hook, creator_key)

    cmd = [
        FFMPEG, '-y',
        '-i', str(raw_path),
        '-t', str(dur),
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '0:a?',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
        '-c:a', 'aac', '-b:a', '192k',
        '-movflags', '+faststart',
        str(mp4_out)
    ]

    print(f"🔧 Rendering separated split layout...")
    res = subprocess.run(cmd, capture_output=True, text=True)

    if res.returncode != 0:
        print(f"❌ FFmpeg error:\n{res.stderr[-500:]}")
        return False

    print(f"✅ Render SUCCESS: {mp4_out.name}  ({mp4_out.stat().st_size // 1024 // 1024} MB)")

    # 3. Extract clean thumbnail at 4s
    subprocess.run([
        FFMPEG, '-y', '-ss', '00:00:04', '-i', str(mp4_out),
        '-vframes', '1', '-q:v', '2', '-update', '1', str(jpg_out)
    ], capture_output=True)

    # 4. Generate post kit (zero branding, clean tags)
    txt_out.write_text(
        f"TITLE: {hook}\n\n"
        f"CAPTION:\n{creator_name} experiencing the craziest moment in GTA 6! #GTA6 #gaming #shorts #viral\n\n"
        f"HASHTAGS:\n#GTA6 #gta6 #gaming #shorts #viral #gamer #vicecity #GTA6clips\n",
        encoding='utf-8'
    )
    json_out.write_text(json.dumps(clip_data, indent=2), encoding='utf-8')

    # 5. Clean up raw slice to conserve disk space
    try:
        raw_path.unlink()
    except Exception:
        pass

    return True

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

        print(f"\n{'='*55}")
        print(f"🚀 Processing Creator: {info['creator']} ({len(info['clips'])} clips)")
        print(f"{'='*55}")

        clips_to_run = info['clips'][args.start_index: args.start_index + args.limit]
        success, fail = 0, 0
        for c in clips_to_run:
            ok = render_clip(c, s, info['creator'], out_folder)
            if ok:
                success += 1
            else:
                fail += 1

        print(f"\n📊 {info['creator']}: {success} done, {fail} failed")

    print("\n🏁 Pipeline execution finished.")

if __name__ == '__main__':
    main()
