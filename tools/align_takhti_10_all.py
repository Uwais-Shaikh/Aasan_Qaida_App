"""Complete, unified alignment for Takhti 10 (Tashdeed): Tracks 10-1 to 10-9.
"""
import os, sys, json, subprocess
import numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ROOT = "c:\\Projects\\qaida-tv"
REC_DIR = os.path.join(ROOT, "recordings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

def get_audio_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    dur = len(x) / 16000.0
    return x, db, dur

def save_timing(key, rule_bounds, segs):
    t = {
        "key": key,
        "auto": False,
        "rule": [round(rule_bounds[0], 2), round(rule_bounds[1], 2)],
        "segments": [[round(s[0], 2), round(s[1], 2)] for s in segs]
    }
    out_path = os.path.join(TIMINGS_DIR, f"{key}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(t, f, indent=2, ensure_ascii=False)
    print(f"Saved {key}.json: rule={t['rule']}, {len(t['segments'])} segments")

def segment_rawan(path, t_start, n_items, sil_thresh=-32.0, min_sil_dur=0.15):
    x, db, dur = get_audio_envelope(path)
    start_frame = int(t_start * 100)
    db_seg = db[start_frame:]
    is_silent = db_seg < sil_thresh
    gaps = []
    in_gap = False
    gap_start = 0
    for i, s in enumerate(is_silent):
        if s and not in_gap:
            in_gap = True
            gap_start = i
        elif not s and in_gap:
            in_gap = False
            g_dur = (i - gap_start) / 100.0
            if g_dur >= min_sil_dur:
                g_mid = t_start + (gap_start + i) / 200.0
                gaps.append((g_dur, g_mid))
    top = sorted(gaps, key=lambda g: g[0], reverse=True)[:n_items - 1]
    bounds = sorted([round(g[1], 2) for g in top])
    segs = []
    prev = t_start
    for b in bounds:
        segs.append([prev, b])
        prev = b
    segs.append([prev, round(dur, 2)])
    return [0.0, t_start], segs

def find_best_silence(db, t_min, t_max):
    idx_min = max(0, int(t_min * 100))
    idx_max = min(len(db), int(t_max * 100))
    best_idx = idx_min + np.argmin(db[idx_min:idx_max])
    return round(best_idx / 100.0, 2)

print("=== Aligning All Takhti 10 Tracks ===")

# --- Track 10-1 (Hijje - 16 items) ---
# Transition search windows between consecutive words
w10_1_trans = [
    (56.0, 57.5),   # 0 to 1
    (67.0, 69.5),   # 1 to 2
    (80.0, 81.5),   # 2 to 3
    (92.0, 94.5),   # 3 to 4
    (101.5, 103.5), # 4 to 5
    (114.5, 116.0), # 5 to 6
    (126.0, 127.0), # 6 to 7
    (138.0, 140.0), # 7 to 8
    (150.5, 153.0), # 8 to 9
    (160.0, 161.5), # 9 to 10
    (173.0, 175.0), # 10 to 11
    (184.0, 186.5), # 11 to 12
    (198.0, 201.5), # 12 to 13
    (209.0, 211.0), # 13 to 14
    (222.0, 223.5), # 14 to 15
]
path_10_1 = os.path.join(REC_DIR, "SABAQ NO-10-1.mp3")
_, db_10_1, dur_10_1 = get_audio_envelope(path_10_1)
b10_1 = [find_best_silence(db_10_1, t0, t1) for t0, t1 in w10_1_trans]
segs_10_1 = []
prev = 45.30
for b in b10_1:
    segs_10_1.append([prev, b])
    prev = b
segs_10_1.append([prev, round(dur_10_1, 2)])
assert len(segs_10_1) == 16, f"Expected 16 segs for 10-1, got {len(segs_10_1)}"
save_timing("10-1", [0.0, 45.30], segs_10_1)

# --- Track 10-2 (Rawaan - 16 items) ---
path_10_2 = os.path.join(REC_DIR, "SABAQ NO-10-2.mp3")
rule_10_2, segs_10_2 = segment_rawan(path_10_2, 42.60, 16)
assert len(segs_10_2) == 16, f"Expected 16 segs for 10-2, got {len(segs_10_2)}"
save_timing("10-2", [0.0, 42.60], segs_10_2)

# --- Track 10-3 (Hijje - 24 items) ---
w10_3_trans = [
    (19.0, 22.0),   # 0 to 1 (dak-kan to saf-fan)
    (34.0, 37.0),   # 1 to 2 (saf-fan to hat-taa)
    (49.0, 52.0),   # 2 to 3 (hat-taa to khar-ra)
    (64.0, 67.0),   # 3 to 4 (khar-ra to haq-qan)
    (79.0, 82.0),   # 4 to 5 (haq-qan to shar-run)
    (94.0, 97.0),   # 5 to 6 (shar-run to lil-laa-hi)
    (109.0, 112.0), # 6 to 7 (lil-laa-hi to hus-si-la)
    (124.0, 126.5), # 7 to 8 (hus-si-la to al-la-ma)
    (139.0, 142.0), # 8 to 9 (al-la-ma to sab-ba-ha)
    (164.0, 167.0), # 9 to 10 (sab-ba-ha to quw-wa-tin)
    (184.0, 187.0), # 10 to 11 (quw-wa-tin to duk-ka-ti)
    (204.0, 207.0), # 11 to 12 (duk-ka-ti to wa-tab-ba)
    (224.0, 227.0), # 12 to 13 (wa-tab-ba to fas-sil)
    (237.0, 240.0), # 13 to 14 (fas-sil to yu-da''-u)
    (256.0, 259.0), # 14 to 15 (yu-da''-u to li-kul-lin)
    (274.0, 277.0), # 15 to 16 (li-kul-lin to li-hub-bi)
    (289.0, 292.0), # 16 to 17 (li-hub-bi to fa-sab-ba)
    (311.0, 314.0), # 17 to 18 (fa-sab-ba to ta-ta-naz-za-lu)
    (344.0, 348.0), # 18 to 19 (ta-ta-naz-za-lu to tu-had-di-thu)
    (369.0, 372.0), # 19 to 20 (tu-had-di-thu to wad-da-'a-ka)
    (394.0, 397.0), # 20 to 21 (wad-da-'a-ka to wa-na''-a-ma-hu)
    (424.0, 427.0), # 21 to 22 (wa-na''-a-ma-hu to yas-sa-ra-hu)
    (449.0, 452.0), # 22 to 23 (yas-sa-ra-hu to 'il-liy-yeen)
]
path_10_3 = os.path.join(REC_DIR, "SABAQ NO-10-3.mp3")
_, db_10_3, dur_10_3 = get_audio_envelope(path_10_3)
b10_3 = [find_best_silence(db_10_3, t0, t1) for t0, t1 in w10_3_trans]
segs_10_3 = []
prev = 6.85
for b in b10_3:
    segs_10_3.append([prev, b])
    prev = b
segs_10_3.append([prev, round(dur_10_3, 2)])
assert len(segs_10_3) == 24, f"Expected 24 segs for 10-3, got {len(segs_10_3)}"
save_timing("10-3", [0.0, 6.85], segs_10_3)

# --- Track 10-4 (Rawaan - 24 items) ---
path_10_4 = os.path.join(REC_DIR, "SABAQ NO-10-4.mp3")
rule_10_4, segs_10_4 = segment_rawan(path_10_4, 6.60, 24)
assert len(segs_10_4) == 24, f"Expected 24 segs for 10-4, got {len(segs_10_4)}"
save_timing("10-4", [0.0, 6.60], segs_10_4)

# --- Track 10-5 (Hijje - 10 items) ---
w10_5_trans = [
    (46.0, 48.0),   # 0 to 1
    (56.5, 58.5),   # 1 to 2
    (68.0, 70.0),   # 2 to 3
    (81.5, 83.5),   # 3 to 4
    (98.5, 100.5),  # 4 to 5 (in-nee to 'an-nee)
    (113.0, 115.5), # 5 to 6 ('an-nee to zan-noo)
    (132.5, 134.5), # 6 to 7 (zan-noo to ya-mun-nu)
    (143.5, 145.5), # 7 to 8 (ya-mun-nu to tu-kin-nu)
    (165.0, 167.0), # 8 to 9 (tu-kin-nu to ya-zun-nu)
]
path_10_5 = os.path.join(REC_DIR, "SABAQ NO-10-5.mp3")
_, db_10_5, dur_10_5 = get_audio_envelope(path_10_5)
b10_5 = [find_best_silence(db_10_5, t0, t1) for t0, t1 in w10_5_trans]
segs_10_5 = []
prev = 36.20
for b in b10_5:
    segs_10_5.append([prev, b])
    prev = b
segs_10_5.append([prev, round(dur_10_5, 2)])
assert len(segs_10_5) == 10, f"Expected 10 segs for 10-5, got {len(segs_10_5)}"
save_timing("10-5", [0.0, 36.20], segs_10_5)

# --- Track 10-6 (Rawaan - 10 items) ---
path_10_6 = os.path.join(REC_DIR, "SABAQ NO-10-6.mp3")
rule_10_6, segs_10_6 = segment_rawan(path_10_6, 35.15, 10)
assert len(segs_10_6) == 10, f"Expected 10 segs for 10-6, got {len(segs_10_6)}"
save_timing("10-6", [0.0, 35.15], segs_10_6)

# --- Track 10-7 (Hijje - 10 items) ---
w10_7_trans = [
    (19.0, 21.0),   # 0 to 1 (thum-ma to 'am-ma)
    (28.0, 30.5),   # 1 to 2 ('am-ma to ham-ma)
    (39.0, 41.5),   # 2 to 3 (ham-ma to lam-maa)
    (54.0, 57.0),   # 3 to 4 (lam-maa to mim-maa)
    (74.0, 76.5),   # 4 to 5 (mim-maa to yu-tim-mu)
    (89.0, 91.5),   # 5 to 6 (yu-tim-mu to dam-ma-ra)
    (106.0, 108.5), # 6 to 7 (dam-ma-ra to asam-ma)
    (124.0, 127.0), # 7 to 8 (asam-ma to halum-ma)
    (142.5, 145.5), # 8 to 9 (halum-ma to atam-ma)
]
path_10_7 = os.path.join(REC_DIR, "SABAQ NO-10-7.mp3")
_, db_10_7, dur_10_7 = get_audio_envelope(path_10_7)
b10_7 = [find_best_silence(db_10_7, t0, t1) for t0, t1 in w10_7_trans]
segs_10_7 = []
prev = 6.75
for b in b10_7:
    segs_10_7.append([prev, b])
    prev = b
segs_10_7.append([prev, round(dur_10_7, 2)])
assert len(segs_10_7) == 10, f"Expected 10 segs for 10-7, got {len(segs_10_7)}"
save_timing("10-7", [0.0, 6.75], segs_10_7)

# --- Track 10-8 (Rawaan - 10 items) ---
path_10_8 = os.path.join(REC_DIR, "SABAQ NO-10-8.mp3")
rule_10_8, segs_10_8 = segment_rawan(path_10_8, 6.90, 10)
assert len(segs_10_8) == 10, f"Expected 10 segs for 10-8, got {len(segs_10_8)}"
save_timing("10-8", [0.0, 6.90], segs_10_8)

# --- Track 10-9 (Rawaan - 11 items) ---
path_10_9 = os.path.join(REC_DIR, "SABAQ NO-10-9.mp3")
rule_10_9, segs_10_9 = segment_rawan(path_10_9, 27.40, 11)
assert len(segs_10_9) == 11, f"Expected 11 segs for 10-9, got {len(segs_10_9)}"
save_timing("10-9", [0.0, 27.40], segs_10_9)

print("\n>>> ALL 9 TRACKS OF TAKHTI 10 ALIGNED SUCCESSFULLY! <<<")
