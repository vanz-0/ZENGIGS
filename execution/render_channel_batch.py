import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_channel_short import build_captions_from_whisper, render_channel_short


def build_nick_01_bullying():
    segments = [
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4", "start_s": 36.5, "dur_s": 5.5, "bw": False, "slowmo": 1.0},
        {"type": "cutaway", "source": "assets/channel_fx/cj_here_we_go_again.mp4", "start_s": 0.0, "dur_s": 2.8},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4", "start_s": 42.0, "dur_s": 8.0, "bw": False, "slowmo": 1.0},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4", "start_s": 55.0, "dur_s": 4.5, "bw": True, "slowmo": 1.35},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4", "start_s": 59.5, "dur_s": 6.0, "bw": False, "slowmo": 1.0},
    ]
    captions = []
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part2_255_432_words.json",
        src_start=36.5, src_dur=5.5, out_offset=0.0, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["SERIOUS", "SHOW", "HOLD"]
    ))
    captions.append({"text": "OH SHIT HERE", "highlight": ["SHIT"], "emoji": "", "start_s": 5.6, "end_s": 6.9, "zone": "cutaway_top"})
    captions.append({"text": "WE GO AGAIN", "highlight": ["WE", "GO", "AGAIN"], "emoji": "💀", "start_s": 7.0, "end_s": 8.2, "zone": "cutaway_top"})
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part2_255_432_words.json",
        src_start=42.0, src_dur=8.0, out_offset=8.3, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["SAYING"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part1_0_110_words.json",
        src_start=55.0, src_dur=4.5, out_offset=16.3, slowmo=1.35,
        zone="seam", highlight_keywords=["GOD", "EXPECT"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part1_0_110_words.json",
        src_start=59.5, src_dur=6.0, out_offset=22.375, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["SORRY", "GOD"]
    ))
    return render_channel_short(
        slug="nick-eh-30-channel-01-bullying-npcs",
        header_title="Nick Eh 30 BULLIES NPCs in GTA6",
        red_words=["BULLIES", "NPCS"],
        orange_words=["GTA6"],
        segments=segments,
        captions=captions,
    )


def build_nick_02_tigers():
    segments = [
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4", "start_s": 109.5, "dur_s": 16.5, "bw": False, "slowmo": 1.0},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4", "start_s": 126.0, "dur_s": 4.0, "bw": True, "slowmo": 1.35},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part2_255_432.mp4", "start_s": 130.0, "dur_s": 8.0, "bw": False, "slowmo": 1.0},
    ]
    captions = []
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part2_255_432_words.json",
        src_start=109.5, src_dur=16.5, out_offset=0.0, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["GREEN", "EYES", "TAZERED", "GOD"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part2_255_432_words.json",
        src_start=126.0, src_dur=4.0, out_offset=16.5, slowmo=1.35,
        zone="seam", highlight_keywords=["TAZERED", "WAIT"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part2_255_432_words.json",
        src_start=130.0, src_dur=8.0, out_offset=21.9, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["TIGERS", "PET", "NO"]
    ))
    return render_channel_short(
        slug="nick-eh-30-channel-02-tigers-menace",
        header_title="Nick Eh 30 FIGHTS TIGERS in GTA6",
        red_words=["FIGHTS", "TIGERS"],
        orange_words=["GTA6"],
        segments=segments,
        captions=captions,
    )


def build_nick_03_slipup():
    segments = [
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4", "start_s": 81.0, "dur_s": 13.5, "bw": False, "slowmo": 1.0},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4", "start_s": 94.5, "dur_s": 4.5, "bw": True, "slowmo": 1.35},
        {"type": "split", "source": ".tmp/nick_eh_30/nick_part1_0_110.mp4", "start_s": 99.0, "dur_s": 7.5, "bw": False, "slowmo": 1.0},
    ]
    captions = []
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part1_0_110_words.json",
        src_start=81.0, src_dur=13.5, out_offset=0.0, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["COCAINE", "SUGAR", "FAMILY", "PET"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part1_0_110_words.json",
        src_start=94.5, src_dur=4.5, out_offset=13.5, slowmo=1.35,
        zone="seam", highlight_keywords=["SORRY", "BUDDY"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/nick_eh_30/nick_part1_0_110_words.json",
        src_start=99.0, src_dur=7.5, out_offset=19.575, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["KARMA", "PURPOSE"]
    ))
    return render_channel_short(
        slug="nick-eh-30-channel-03-cocaine-slipup",
        header_title="Nick Eh 30 SLIPS UP in GTA6",
        red_words=["SLIPS", "UP"],
        orange_words=["GTA6"],
        segments=segments,
        captions=captions,
    )


def build_foltyn_01_whistle():
    src = ".tmp/foltyn/foltyn_mansions.mp4"
    f_fc = "crop=416:234:2:32"
    f_gp = "crop=1200:800:460:40"
    segments = [
        {"type": "split", "source": src, "fc_crop": f_fc, "gp_crop": f_gp, "start_s": 541.5, "dur_s": 20.7, "bw": False, "slowmo": 1.0},
        {"type": "split", "source": src, "fc_crop": f_fc, "gp_crop": f_gp, "start_s": 562.2, "dur_s": 4.4, "bw": True, "slowmo": 1.5},
        {"type": "split", "source": src, "fc_crop": f_fc, "gp_crop": f_gp, "start_s": 566.6, "dur_s": 18.0, "bw": False, "slowmo": 1.0},
    ]
    captions = []
    captions.extend(build_captions_from_whisper(
        ".tmp/foltyn/foltyn_mansions_words.json",
        src_start=541.5, src_dur=20.7, out_offset=0.0, slowmo=1.0,
        zone="gameplay_top", highlight_keywords=["WHISTLE", "SMART", "COMING", "GRAB"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/foltyn/foltyn_mansions_words.json",
        src_start=562.2, src_dur=4.4, out_offset=20.7, slowmo=1.5,
        zone="seam", highlight_keywords=["CHOKED", "YES", "GOSH"]
    ))
    captions.extend(build_captions_from_whisper(
        ".tmp/foltyn/foltyn_mansions_words.json",
        src_start=566.6, src_dur=18.0, out_offset=27.3, slowmo=1.0,
        zone="gameplay_top", highlight_keywords=["GRAB", "PERFECTLY", "SEE", "NOT"]
    ))
    return render_channel_short(
        slug="foltyn-channel-01-whistle-ambush",
        header_title="Can't believe this ACTUALLY WORKED",
        red_words=["ACTUALLY", "WORKED"],
        orange_words=[],
        segments=segments,
        captions=captions,
    )


def build_kai_01_cash():
    src = "output/campaign_45/kai_cenat/kai-04-how-much-money.mp4"
    k_fc = "crop=1080:680:0:80"
    k_gp = "crop=1080:900:0:890"
    segments = [
        {"type": "split", "source": src, "src_scale": "1080:1920", "fc_crop": k_fc, "gp_crop": k_gp, "start_s": 0.0, "dur_s": 4.8, "bw": False, "slowmo": 1.0},
        {"type": "split", "source": src, "src_scale": "1080:1920", "fc_crop": k_fc, "gp_crop": k_gp, "start_s": 4.8, "dur_s": 2.8, "bw": True, "slowmo": 1.35},
        {"type": "split", "source": src, "src_scale": "1080:1920", "fc_crop": k_fc, "gp_crop": k_gp, "start_s": 7.6, "dur_s": 10.0, "bw": False, "slowmo": 1.0},
    ]
    captions = build_captions_from_whisper(
        ".tmp/channel_shorts/kai_04_money_words.json",
        src_start=0.0, src_dur=4.8, out_offset=0.0, slowmo=1.0,
        zone="gameplay_bottom", highlight_keywords=["MONEY", "VALENTINO"]
    )
    return render_channel_short(
        slug="kai-cenat-channel-01-counts-cash",
        header_title="Kai Cenat COUNTS CASH in GTA6",
        red_words=["COUNTS", "CASH"],
        orange_words=["GTA6"],
        segments=segments,
        captions=captions,
    )


def main():
    builders = [build_nick_01_bullying, build_nick_02_tigers, build_nick_03_slipup, build_kai_01_cash]
    ok = 0
    for fn in builders:
        if fn():
            ok += 1
    print(f"\nFinished {ok}/{len(builders)} channel Shorts!")


if __name__ == "__main__":
    main()
