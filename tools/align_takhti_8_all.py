"""Complete, unified alignment for Takhti 8 (Sukoon / Jazm): Tracks 8-1 to 8-8.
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

def align_8_1():
    key = "8-1"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    start_time = 52.20
    v_idx = np.flatnonzero(db > -35)
    end_time = round(v_idx[-1] * 0.01 + 0.3, 2)
    s_frame = int(start_time / 0.01)
    e_frame = int(end_time / 0.01)

    voiced = db > -32
    chunks = []
    in_chunk = False
    c_start = 0
    for f in range(s_frame, e_frame):
        if voiced[f]:
            if not in_chunk:
                in_chunk = True
                c_start = f
        else:
            if in_chunk:
                in_chunk = False
                dur = (f - c_start) * 0.01
                if dur >= 0.2:
                    chunks.append((round(c_start * 0.01, 2), round(f * 0.01, 2)))
    if in_chunk:
        chunks.append((round(c_start * 0.01, 2), round(e_frame * 0.01, 2)))

    # Exactly 80 chunks -> 20 items of 4 chunks each
    boundaries = []
    for item_idx in range(19):
        end_chunk = chunks[(item_idx + 1) * 4 - 1]
        next_chunk = chunks[(item_idx + 1) * 4]
        cut = round((end_chunk[1] + next_chunk[0]) / 2.0, 2)
        boundaries.append(cut)

    cuts = [start_time] + boundaries + [end_time]
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(20)]
    save_timing(key, [0.47, start_time], segs)
    return segs

def align_8_3():
    key = "8-3"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    start_time = 5.80
    v_idx = np.flatnonzero(db > -35)
    end_time = round(v_idx[-1] * 0.01 + 0.3, 2)

    approx_cuts = [
        20.5, 35.5, 50.5, 65.0, 83.5, 97.0, 111.5, 127.5,
        142.5, 158.5, 176.5, 189.5, 204.5, 221.5, 233.5, 248.5,
        264.5, 276.5, 292.5, 306.5, 322.5, 338.5, 355.5, 369.5,
        387.0, 399.5, 413.5, 430.5, 444.5
    ]

    boundaries = []
    for ac in approx_cuts:
        sf = int((ac - 1.5) / 0.01)
        ef = int((ac + 1.5) / 0.01)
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
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(30)]
    save_timing(key, [0.51, start_time], segs)
    return segs

def align_8_5():
    key = "8-5"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    start_time = 5.00
    v_idx = np.flatnonzero(db > -35)
    end_time = round(v_idx[-1] * 0.01 + 0.3, 2)

    approx_cuts = [
        26.5, 48.5, 76.5, 91.5, 107.0, 126.5, 152.0, 173.5, 196.5, 218.5,
        240.5, 260.0, 280.0, 302.0, 322.5, 344.0, 364.0, 387.0, 407.0, 428.0,
        448.0, 468.5, 508.5, 523.5, 548.5, 568.5, 588.0, 607.5, 623.0, 643.0,
        662.5, 674.0, 689.0, 705.0
    ]

    boundaries = []
    for ac in approx_cuts:
        sf = int((ac - 2.0) / 0.01)
        ef = int((ac + 2.0) / 0.01)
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
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(35)]
    save_timing(key, [0.24, start_time], segs)
    return segs

def align_8_7():
    key = "8-7"
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    start_time = 25.40
    v_idx = np.flatnonzero(db > -35)
    end_time = round(v_idx[-1] * 0.01 + 0.3, 2)

    approx_cuts = [
        47.8, 72.5, 87.8, 109.8, 122.5, 146.0, 160.5, 185.0, 211.0, 225.8,
        255.2, 268.5, 288.8, 314.0, 334.0, 368.5, 382.0, 407.0, 421.0, 439.5,
        455.8, 469.0, 490.0
    ]

    boundaries = []
    for ac in approx_cuts:
        sf = int((ac - 2.0) / 0.01)
        ef = int((ac + 2.0) / 0.01)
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
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(24)]
    save_timing(key, [0.47, start_time], segs)
    return segs

def segment_rawan(key, rule_end, count, rule_start=0.05):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)

    v_idx = np.flatnonzero(db > -40)
    act_rule_start = round(float(v_idx[0] * 0.01), 2) if len(v_idx) > 0 else float(rule_start)
    rule_bounds = [act_rule_start, float(rule_end)]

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

print("=== Aligning All Takhti 8 Tracks ===")
align_8_1()
segment_rawan("8-2", 51.00, 20)
align_8_3()
segment_rawan("8-4", 5.80, 30)
align_8_5()
segment_rawan("8-6", 5.20, 35)
align_8_7()
segment_rawan("8-8", 23.80, 24)
print("=== All Takhti 8 Tracks Aligned Successfully ===")
