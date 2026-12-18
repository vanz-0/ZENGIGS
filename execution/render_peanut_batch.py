import os
import sys
import subprocess
from pathlib import Path
import yt_dlp

FFMPEG = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffmpeg.exe'
BADGE = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/assets/hire_clippers_badge_320.png'
OUT_DIR = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/output/peanut')
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Next clips to download and render
CLIPS = [
    {
        'id': 'peanut-bigfoot-tree-crash',
        'video_id': 'MzVm5hIwjrc',
        'start_s': 304,
        'end_s': 360,
        'dur': 54,
        'hook': 'CLOSE CALL IN GTA 6',
        'caption': 'Peanut: Close one right there boys! The most chaotic off-road crash in GTA 6! #Peanut #GTA6 #Clipup #HireClippers #gaming #shorts',
    },
    {
        'id': 'peanut-gang-leader-standoff',
        'video_id': 'MzVm5hIwjrc',
        'start_s': 365,
        'end_s': 425,
        'dur': 58,
        'hook': 'PEANUT VS GTA 6 GANG LEADER',
        'caption': 'Peanut cannot believe the plot twist with this M7 gang leader in GTA 6! #Peanut #GTA6 #Clipup #HireClippers #gaming #shorts',
    }
]

ffmpeg_dir = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin'
os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')

for c in CLIPS:
    clip_id = c['id']
    vid = c['video_id']
    start_s = c['start_s']
    end_s = c['end_s']
    dur = c['dur']
    hook = c['hook']
    caption = c['caption']
    
    raw_path = f'.tmp/peanut_{clip_id}_raw.mp4'
    mp4_out = OUT_DIR / f'{clip_id}.mp4'
    jpg_out = OUT_DIR / f'{clip_id}.jpg'
    txt_out = OUT_DIR / f'{clip_id}.txt'
    json_out = OUT_DIR / f'{clip_id}.json'
    
    print(f"\n==========================================")
    print(f"🎬 Processing: {clip_id} ({dur}s)")
    print(f"==========================================")
    
    # 1. Download clean section
    if not os.path.exists(raw_path):
        print(f"Downloading section {start_s}s - {end_s}s...")
        ydl_opts = {
            'ffmpeg_location': ffmpeg_dir,
            'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best',
            'download_ranges': yt_dlp.utils.download_range_func(None, [(start_s, end_s)]),
            'force_keyframes_at_cuts': True,
            'outtmpl': raw_path,
            'quiet': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f'https://www.youtube.com/watch?v={vid}'])
    
    # 2. Render Option A with FFmpeg
    print("Rendering vertical video with dynamic blur...")
    hook_drawtext = (
        f"drawtext=text='{hook}':"
        "font='Arial':fontsize=52:fontcolor=yellow:"
        "box=1:boxcolor=black@0.75:boxborderw=18:"
        "x=(w-text_w)/2:y=480"
    )
    
    filter_complex = (
        '[0:v]split=2[fg][bg];'
        '[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=22:5,colorchannelmixer=aa=1.0:rr=0.45:gg=0.45:bb=0.45[bg_dim];'
        '[fg]scale=1040:585[fg_scaled];'
        '[bg_dim][fg_scaled]overlay=(W-w)/2:(H-h)/2[base];'
        f'[base]{hook_drawtext}[with_hook];'
        '[with_hook][1:v]overlay=720:200[v]'
    )
    
    cmd = [
        FFMPEG, '-y',
        '-i', raw_path,
        '-i', BADGE,
        '-t', str(dur),
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '0:a',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
        '-c:a', 'aac', '-b:a', '192k',
        str(mp4_out)
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"✅ RENDER SUCCESS: {mp4_out.name}")
        # Thumbnail
        subprocess.run([
            FFMPEG, '-y',
            '-ss', '00:00:05',
            '-i', str(mp4_out),
            '-vframes', '1',
            '-q:v', '2',
            str(jpg_out)
        ], capture_output=True)
        
        # Post kit
        txt_out.write_text(
            f"TITLE: {hook}\n\n"
            f"CAPTION:\n{caption}\n\n"
            f"HASHTAGS:\n#GTA6 #gta6 #Clipup #HireClippers #Peanut #gaming #shorts #viral\n",
            encoding='utf-8'
        )
        
        # JSON
        json_out.write_text(
            f'{{\n  "id": "{clip_id}",\n  "video_id": "{vid}",\n  "start_s": {start_s},\n  "dur": {dur},\n  "hook": "{hook}",\n  "badge": "Hire Clippers",\n  "layout": "Option A (Dynamic Blur)"\n}}',
            encoding='utf-8'
        )
        print(f"✅ Generated .jpg thumbnail, .txt post kit, and .json metadata for {clip_id}")
    else:
        print(f"❌ RENDER FAILED: {res.stderr[-250:]}")

print("\n🎉 BATCH COMPLETED!")
