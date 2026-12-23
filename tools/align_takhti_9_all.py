"""Complete, unified alignment for Takhti 9 (Qalqala): Tracks 9-1 and 9-2.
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
        "rule": rule_bounds,
        "segments": segs,
        "parts": {}
    }
    tpath = os.path.join(TIMINGS_DIR, f"{key}.json")
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    print(f"Track {key}: saved {len(segs)} segments -> {tpath} (rule: {rule_bounds})")

def align_9_1():
    key = "9-1"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    start_time = 52.60
    v_idx = np.flatnonzero(db > -35)
    end_time = round(v_idx[-1] * 0.01 + 0.3, 2)

    approx_cuts = [
        70.0, 85.5, 97.6, 107.0, 117.0, 130.0, 142.0, 156.0, 172.0, 189.0,
        205.0, 225.0, 245.0, 265.0, 278.0, 295.0, 315.0, 335.0, 350.0, 365.0,
        381.0, 398.0, 415.0, 430.0, 445.0, 455.0, 468.0, 480.0
    ]

    boundaries = []
    for ac in approx_cuts:
        sf = int((ac - 2.5) / 0.01)
        ef = int((ac + 2.5) / 0.01)
        min_idx = np.argmin(db[sf:ef])
        vf = sf + min_idx
        left = vf
        while left > sf and db[left] < -32:
            left -= 1
        right = vf
        while right < ef and db[right] < -32:
            right += 1
        cut = round((left + right) * 0.005, 2)
        boundaries.append(cut)

    cuts = [start_time] + boundaries + [end_time]
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(29)]
    save_timing(key, [0.22, start_time], segs)
    return segs

def align_9_2():
    key = "9-2"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    rule_end = 53.80
    count = 29

    v_idx = np.flatnonzero(db > -40)
    rule_start = round(float(v_idx[0] * 0.01), 2) if len(v_idx) > 0 else 0.22
    rule_bounds = [rule_start, float(rule_end)]

    post_rule = int((rule_end + 0.3) / 0.01)
    voiced = db > -30
    v_post = np.flatnonzero(voiced[post_rule:])
    first_v = post_rule + v_post[0]
    last_v = post_rule + v_post[-1]

    gaps = []
    i = first_v
    while i <= last_v:
        if not voiced[i]:
            j = i
            while j <= last_v and not voiced[j]:
                j += 1
            dur_gap = (j - i) * 0.01
            if dur_gap >= 0.15:
                gaps.append((dur_gap, i, j))
            i = j
        else:
            i += 1

    longest = sorted(gaps, key=lambda g: g[0], reverse=True)[: count - 1]
    chosen = sorted(longest, key=lambda g: g[1])

    item0_start = max(rule_end, round((first_v - 15) * 0.01, 2))
    bounds = [int(item0_start / 0.01)] + [p for g in chosen for p in (g[1], g[2])] + [last_v + 15]
    segs = [[round(float(bounds[k]*0.01), 2), round(float(bounds[k+1]*0.01), 2)] for k in range(0, len(bounds), 2)]

    if len(segs) > count:
        segs = segs[:count]
    while len(segs) < count:
        last = segs[-1]
        segs.append([last[1], min(total_dur, last[1] + 2.0)])

    save_timing(key, rule_bounds, segs)
    return segs

print("=== Aligning Takhti 9 Tracks (9-1 and 9-2) ===")
align_9_1()
align_9_2()
print("=== Takhti 9 Aligned Successfully ===")
