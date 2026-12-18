import os
import sys
import json
import subprocess
from pathlib import Path
import yt_dlp

FFMPEG = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/bin/ffmpeg.exe'
BADGE = 'C:/Users/Admin/OneDrive/Desktop/ZENGIGS/gta6-stream-clipper/assets/hire_clippers_badge_320.png'
OUT_DIR = Path('C:/Users/Admin/OneDrive/Desktop/ZENGIGS/output/peanut')
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Curated Viral Peanut Clips
CLIPS = [
    {
        'id': 'peanut-cop-ambush-getaway',
        'video_id': 'MzVm5hIwjrc',
        'ss': 1142,   # 19m02s
        'dur': 55,
        'hook': 'GTA 6 COP AMBUSH GOES WRONG',
        'caption': 'Peanut gets ambushed by police in Westbell County and barely escapes! #Peanut #GTA6 #Clipup #HireClippers #gaming #shorts',
    },
    {
        'id': 'peanut-bigfoot-tree-crash',
        'video_id': 'MzVm5hIwjrc',
        'ss': 304,    # 05m04s
        'dur': 54,
        'hook': 'CLOSE CALL IN GTA 6',
        'caption': 'Peanut: Close one right there boys! The most chaotic off-road crash in GTA 6! #Peanut #GTA6 #Clipup #HireClippers #gaming #shorts',
    },
    {
        'id': 'peanut-gang-leader-standoff',
        'video_id': 'MzVm5hIwjrc',
        'ss': 365,    # 06m05s
        'dur': 58,
        'hook': 'PEANUT VS GTA 6 GANG LEADER',
        'caption': 'Peanut cannot believe the plot twist with this M7 gang leader in GTA 6! #Peanut #GTA6 #Clipup #HireClippers #gaming #shorts',
    }
]

def render_clip(clip_data):
    clip_id = clip_data['id']
    vid = clip_data['video_id']
    ss = clip_data['ss']
    dur = clip_data['dur']
    hook = clip_data['hook']
    caption = clip_data['caption']
    
    mp4_out = OUT_DIR / f'{clip_id}.mp4'
    jpg_out = OUT_DIR / f'{clip_id}.jpg'
    txt_out = OUT_DIR / f'{clip_id}.txt'
    json_out = OUT_DIR / f'{clip_id}.json'
    
    print(f"\n==================================================")
    print(f"🎬 Processing: {clip_id} ({dur}s at ss={ss})")
    print(f"==================================================")
    
    # 1. Fetch direct URLs for video and audio
    print(f"Fetching stream URLs for {vid}...")
    ydl_opts = {'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f'https://www.youtube.com/watch?v={vid}', download=False)
        
        # Best 1080p or 720p H.264
        v_url = None
        for fid in ['312', '299', '311', '298', '136', '137']:
            for f in info.get('formats', []):
                if f.get('format_id') == fid:
                    v_url = f.get('url')
                    break
            if v_url:
                break
        
        # Audio (140 is 128k aac)
        a_url = None
        for f in info.get('formats', []):
            if f.get('format_id') == '140':
                a_url = f.get('url')
                break
                
    if not v_url or not a_url:
        print(f"❌ Failed to get streaming URLs for {clip_id}")
        return False
        
    print(f"Got stream URLs! Rendering Option A with FFmpeg...")
    
    # Option A Filtergraph:
    # Input 0: v_url
    # Input 1: a_url (audio only)
    # Input 2: BADGE (image video stream [2:v])
    
    hook_drawtext = (
        f"drawtext=text='{hook}':"
        "font='Arial':fontsize=52:fontcolor=yellow:"
        "box=1:boxcolor=black@0.75:boxborderw=18:"
        "x=(w-text_w)/2:y=480"
    )
    
    filter_complex = (
        f"[0:v]split=2[fg][bg];"
        f"[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=22:5,colorchannelmixer=aa=1.0:rr=0.45:gg=0.45:bb=0.45[bg_dim];"
        f"[fg]scale=1040:585[fg_scaled];"
        f"[bg_dim][fg_scaled]overlay=(W-w)/2:(H-h)/2[base];"
        f"[base]{hook_drawtext}[with_hook];"
        f"[with_hook][2:v]overlay=720:200[v]"
    )
    
    hours = ss // 3600
    mins = (ss % 3600) // 60
    secs = ss % 60
    ss_str = f"{hours:02d}:{mins:02d}:{secs:02d}"
    
    cmd = [
        FFMPEG, '-y',
        '-ss', ss_str,
        '-i', v_url,
        '-ss', ss_str,
        '-i', a_url,
        '-i', BADGE,
        '-t', str(dur),
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '1:a',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
        '-c:a', 'aac', '-b:a', '192k',
        str(mp4_out)
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"✅ RENDER SUCCESS: {mp4_out.name}")
        
        # Generate thumbnail
        thumb_cmd = [
            FFMPEG, '-y',
            '-ss', '00:00:05',
            '-i', str(mp4_out),
            '-vframes', '1',
            '-q:v', '2',
            str(jpg_out)
        ]
        subprocess.run(thumb_cmd, capture_output=True)
        
        # Write .txt post kit
        txt_content = (
            f"TITLE: {hook}\n\n"
            f"CAPTION:\n{caption}\n\n"
            f"HASHTAGS:\n#GTA6 #gta6 #Clipup #HireClippers #Peanut #gaming #shorts #viral\n"
        )
        txt_out.write_text(txt_content, encoding='utf-8')
        
        # Write .json metadata
        meta = {
            'id': clip_id,
            'source_video_id': vid,
            'ss': ss,
            'dur': dur,
            'hook': hook,
            'caption': caption,
            'badge': 'Hire Clippers 320x106',
            'layout': 'Option A (Dynamic Blur 1080x1920)'
        }
        json_out.write_text(json.dumps(meta, indent=2), encoding='utf-8')
        return True
    else:
        print(f"❌ RENDER FAILED: {res.stderr[-300:]}")
        return False

if __name__ == '__main__':
    print(f"Starting Peanut GTA 6 batch processor for {len(CLIPS)} curated clips...")
    for c in CLIPS:
        render_clip(c)
    print("\n🎉 ALL PEANUT CLIPS PROCESSED!")
