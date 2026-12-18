from pathlib import Path
from render_channel_short import build_captions_from_whisper, render_channel_short, OUT_DIR
import render_channel_short as rcs

# Save into output/channel_shorts/top5
rcs.OUT_DIR = Path("output/channel_shorts/top5")
rcs.OUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    jobs = [
        {
            "slug": "top5-01-beer-jewelry-robbery",
            "header_title": "Beer Is ALL YOU NEED in GTA6",
            "red_words": ["ALL", "YOU", "NEED"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts/short_1_kWY7OidIIuU.mp4",
                "src_scale": "2160:3840",
                "gp_crop": "crop=2160:2100:0:1120",
                "start_s": 0.0,
                "dur_s": 51.4,
            }],
            "captions": [],
        },
        {
            "slug": "top5-02-goronix-dream-car",
            "header_title": "He Found His PEACH CAR in GTA6",
            "red_words": ["PEACH", "CAR"],
            "orange_words": ["GTA6"],
            "segments": [
                {
                    "type": "split",
                    "source": ".tmp/yt_5shorts/short_2_nujo6yO95zk.mp4",
                    "src_scale": "1080:1920",
                    "fc_crop": "crop=600:540:240:0",
                    "gp_crop": "crop=1080:940:0:770",
                    "start_s": 19.0,
                    "dur_s": 5.5,
                },
                {
                    "type": "split",
                    "source": ".tmp/yt_5shorts/short_2_nujo6yO95zk.mp4",
                    "src_scale": "1080:1920",
                    "fc_crop": "crop=600:540:240:0",
                    "gp_crop": "crop=1080:940:0:770",
                    "start_s": 31.0,
                    "dur_s": 7.5,
                },
            ],
            "captions": (
                build_captions_from_whisper(
                    ".tmp/yt_5shorts/short_2_nujo6yO95zk_words.json",
                    src_start=19.0, src_dur=5.5, out_offset=0.0,
                    zone="gameplay_top", highlight_keywords=["PEACH", "GIANT", "GARAGE"]
                )
                + build_captions_from_whisper(
                    ".tmp/yt_5shorts/short_2_nujo6yO95zk_words.json",
                    src_start=31.0, src_dur=7.5, out_offset=5.5,
                    zone="gameplay_top", highlight_keywords=["PEACH", "GRAB", "YEAR"]
                )
            ),
        },
        {
            "slug": "top5-03-meanwhile-highway-chaos",
            "header_title": "Meanwhile Him IN GTA6",
            "red_words": ["Meanwhile"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "split",
                "source": ".tmp/yt_5shorts/short_3_rHkfn5r6SpQ.mp4",
                "src_scale": "1080:1920",
                "fc_crop": "crop=920:680:80:170",
                "gp_crop": "crop=1080:800:0:1025",
                "start_s": 0.0,
                "dur_s": 34.0,
            }],
            "captions": build_captions_from_whisper(
                ".tmp/yt_5shorts/short_3_rHkfn5r6SpQ_words.json",
                src_start=0.0, src_dur=34.0, out_offset=0.0,
                zone="gameplay_top", highlight_keywords=["WATCH", "EMPTY", "YEAH"]
            ),
        },
        {
            "slug": "top5-04-looney-tunes-trap",
            "header_title": "He Fell For A LOONEY TUNES TRAP",
            "red_words": ["LOONEY", "TUNES", "TRAP"],
            "orange_words": [],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts/short_4_1PW9Wv0TeOk.mp4",
                "src_scale": "1080:1920",
                "gp_crop": "crop=1080:1060:0:590",
                "start_s": 0.0,
                "dur_s": 18.2,
            }],
            "captions": [],
        },
        {
            "slug": "top5-05-rockstar-said-no",
            "header_title": "Rockstar Said NOPE in GTA6",
            "red_words": ["NOPE"],
            "orange_words": ["GTA6"],
            "segments": [{
                "type": "gameplay",
                "source": ".tmp/yt_5shorts/short_5_c9jnoGauS1k.mp4",
                "src_scale": "1080:1920",
                "gp_crop": "crop=1080:970:0:470",
                "start_s": 0.0,
                "dur_s": 17.9,
            }],
            "captions": [],
        },
    ]

    ok = 0
    for j in jobs:
        if render_channel_short(**j):
            ok += 1
    print(f"\nFinished {ok}/{len(jobs)} Top 5 Shorts!")


if __name__ == "__main__":
    main()
