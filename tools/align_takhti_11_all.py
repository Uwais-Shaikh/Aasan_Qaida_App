"""Complete, unified alignment for Takhti 11 (Izhaar): Tracks 11-1 to 11-4.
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

print("=== Aligning All Takhti 11 Tracks ===")

# --- Track 11-1 (Hijje - 18 items) ---
w11_1_trans = [
    (86.0, 90.0),   # 0 to 1 ('an amree to wa-man hadamahaa)
    (127.0, 131.0), # 1 to 2 (wa-man hadamahaa to min 'alaqin)
    (162.0, 166.0), # 2 to 3 (min 'alaqin to wa-man hawlahoo)
    (201.0, 205.0), # 3 to 4 (wa-man hawlahoo to min ghillin)
    (226.5, 230.5), # 4 to 5 (min ghillin to min khayrin)
    (247.0, 251.0), # 5 to 6 (min khayrin to li-man khashiya)
    (286.0, 290.0), # 6 to 7 (li-man khashiya to man ootiya)
    (310.5, 314.5), # 7 to 8 (man ootiya to man khaafa)
    (335.5, 339.5), # 8 to 9 (man khaafa to min ayyin)
    (363.0, 367.0), # 9 to 10 (min ayyin to min akheehi)
    (393.0, 397.0), # 10 to 11 (min akheehi to wa-li-an'aamikum)
    (430.0, 434.0), # 11 to 12 (wa-li-an'aamikum to man adhina)
    (453.0, 457.0), # 12 to 13 (man adhina to man khaffat)
    (480.0, 484.0), # 13 to 14 (man khaffat to min alfin)
    (505.0, 509.0), # 14 to 15 (min alfin to min haadin)
    (528.0, 532.0), # 15 to 16 (min haadin to min khawfin)
    (551.5, 555.5), # 16 to 17 (min khawfin to yan-haa)
]
path_11_1 = os.path.join(REC_DIR, "SABAQ NO-11-1.mp3")
_, db_11_1, dur_11_1 = get_audio_envelope(path_11_1)
b11_1 = [find_best_silence(db_11_1, t0, t1) for t0, t1 in w11_1_trans]
segs_11_1 = []
prev = 64.40
for b in b11_1:
    segs_11_1.append([prev, b])
    prev = b
segs_11_1.append([prev, round(dur_11_1, 2)])
assert len(segs_11_1) == 18, f"Expected 18 segs for 11-1, got {len(segs_11_1)}"
save_timing("11-1", [0.0, 64.40], segs_11_1)

# --- Track 11-2 (Rawaan - 18 items) ---
path_11_2 = os.path.join(REC_DIR, "SABAQ NO-11-2.mp3")
rule_11_2, segs_11_2 = segment_rawan(path_11_2, 65.30, 18)
assert len(segs_11_2) == 18, f"Expected 18 segs for 11-2, got {len(segs_11_2)}"
save_timing("11-2", [0.0, 65.30], segs_11_2)

# --- Track 11-3 (Hijje - 17 items) ---
w11_3_trans = [
    (52.5, 56.5),   # 0 to 1 (wa-layalin 'ashrin to 'abdan idhaa)
    (87.0, 91.0),   # 1 to 2 ('abdan idhaa to rizqan hasanan)
    (115.0, 119.0), # 2 to 3 (rizqan hasanan to qawmin haadin)
    (147.0, 151.0), # 3 to 4 (qawmin haadin to qur'aanan 'arabiyyaa)
    (207.0, 211.0), # 4 to 5 (qur'aanan 'arabiyyaa to kaadhibatin khaati'atin)
    (267.0, 271.0), # 5 to 6 (kaadhibatin khaati'atin to naarun haamiyatun)
    (314.5, 318.5), # 6 to 7 (naarun haamiyatun to ghaniyyun hameedun)
    (367.0, 371.0), # 7 to 8 (ghaniyyun hameedun to haasidin idhaa)
    (407.0, 411.0), # 8 to 9 (haasidin idhaa to ghaasiqin idhaa)
    (445.0, 449.0), # 9 to 10 (ghaasiqin idhaa to karratun khaasiratun)
    (485.0, 489.0), # 10 to 11 (karratun khaasiratun to li-yawmin 'azeemin)
    (527.0, 531.0), # 11 to 12 (li-yawmin 'azeemin to shay'in khalaqahoo)
    (567.0, 571.0), # 12 to 13 (shay'in khalaqahoo to kufuwan ahadun)
    (607.0, 611.0), # 13 to 14 (kufuwan ahadun to salaamun hiya)
    (645.0, 649.0), # 14 to 15 (salaamun hiya to kitaabun hakeemun)
    (707.0, 711.0), # 15 to 16 (kitaabun hakeemun to dharratin khayran)
]
path_11_3 = os.path.join(REC_DIR, "SABAQ NO-11-3.mp3")
_, db_11_3, dur_11_3 = get_audio_envelope(path_11_3)
b11_3 = [find_best_silence(db_11_3, t0, t1) for t0, t1 in w11_3_trans]
segs_11_3 = []
prev = 9.55
for b in b11_3:
    segs_11_3.append([prev, b])
    prev = b
segs_11_3.append([prev, round(dur_11_3, 2)])
assert len(segs_11_3) == 17, f"Expected 17 segs for 11-3, got {len(segs_11_3)}"
save_timing("11-3", [0.0, 9.55], segs_11_3)

# --- Track 11-4 (Rawaan - 17 items) ---
path_11_4 = os.path.join(REC_DIR, "SABAQ NO-11-4.mp3")
rule_11_4, segs_11_4 = segment_rawan(path_11_4, 10.50, 17)
assert len(segs_11_4) == 17, f"Expected 17 segs for 11-4, got {len(segs_11_4)}"
save_timing("11-4", [0.0, 10.50], segs_11_4)

print("\n>>> ALL 4 TRACKS OF TAKHTI 11 ALIGNED SUCCESSFULLY! <<<")
