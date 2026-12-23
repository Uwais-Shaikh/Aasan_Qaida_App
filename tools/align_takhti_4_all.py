"""Complete, unified alignment for Takhti 4 (Huroof-e-Maddah): Tracks 4-1 to 4-14.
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

def segment_hijje(key, start_time, end_time, count, min_dur, max_dur, rule_end):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)

    boundaries = []
    cur = start_time
    needed_cuts = count - 1
    for i in range(needed_cuts):
        search_s = cur + min_dur
        search_e = min(end_time - 0.2, cur + max_dur)
        if search_e <= search_s:
            search_e = search_s + 1.0
        sf = int(search_s / 0.01)
        ef = int(search_e / 0.01)
        sub_db = db[sf:ef]
        if len(sub_db) == 0:
            cut = round(cur + min_dur, 2)
            boundaries.append(cut)
            cur = cut
            continue
        min_idx = np.argmin(sub_db)
        vf = sf + min_idx
        left = vf
        while left > sf and db[left] < -33:
            left -= 1
        right = vf
        while right < ef and db[right] < -33:
            right += 1
        cut = round((left + right) * 0.005, 2)
        boundaries.append(cut)
        cur = cut

    cuts = [start_time] + boundaries + [end_time]
    segs = [[round(cuts[i], 2), round(cuts[i+1], 2)] for i in range(count)]

    # First voiced frame in rule
    v_idx = np.flatnonzero(db > -40)
    rule_start = round(v_idx[0] * 0.01, 2) if len(v_idx) > 0 else 0.05

    t = {
        "key": key,
        "auto": False,
        "rule": [rule_start, rule_end],
        "segments": segs,
        "parts": {}
    }
    tpath = os.path.join(TIMINGS_DIR, f"{key}.json")
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    print(f"Hijje {key}: {len(segs)} segments saved -> {tpath} (rule: [{rule_start}, {rule_end}])")
    return segs

def segment_rawan(key, rule_end, item0_start, count):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)

    v_idx = np.flatnonzero(db > -40)
    rule_start = round(v_idx[0] * 0.01, 2) if len(v_idx) > 0 else 0.05
    rule_bounds = [rule_start, rule_end]

    start_frame = int(item0_start / 0.01)
    voiced = db > -35
    v_post = np.flatnonzero(voiced[start_frame:])
    if len(v_post) == 0:
        print(f"Error in {key}: no voiced post frames")
        return
    last_frame = start_frame + v_post[-1]

    gaps = []
    i = start_frame
    while i <= last_frame:
        if not voiced[i]:
            j = i
            while j <= last_frame and not voiced[j]:
                j += 1
            dur_gap = (j - i) * 0.01
            if dur_gap >= 0.15:
                gaps.append((dur_gap, i, j))
            i = j
        else:
            i += 1

    if len(gaps) < count - 1:
        # Fallback to lower threshold if needed
        gaps = []
        i = start_frame
        while i <= last_frame:
            if not voiced[i]:
                j = i
                while j <= last_frame and not voiced[j]:
                    j += 1
                dur_gap = (j - i) * 0.01
                if dur_gap >= 0.10:
                    gaps.append((dur_gap, i, j))
                i = j
            else:
                i += 1

    longest = sorted(gaps, key=lambda g: g[0], reverse=True)[: count - 1]
    chosen = sorted(longest, key=lambda g: g[1])
    bounds = [start_frame] + [x for g in chosen for x in (g[1], g[2])] + [last_frame + 5]
    segs = [[round(bounds[k]*0.01, 2), round(bounds[k+1]*0.01, 2)] for k in range(0, len(bounds), 2)]

    if len(segs) > count:
        segs = segs[:count]
    while len(segs) < count:
        last = segs[-1]
        segs.append([last[1], min(total_dur, last[1] + 2.0)])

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
    print(f"Rawaan {key}: {len(segs)} segments saved -> {tpath} (rule: {rule_bounds})")
    return segs

if __name__ == '__main__':
    print("=== Aligning Sabaq 4 (Takhti 4: Huroof-e-Maddah) ===")

    # Pair 1: Alif Maddah takhti
    print("\n--- 4-1 & 4-2 (Alif Maddah Takhti, 28 letters) ---")
    segment_hijje("4-1", start_time=71.50, end_time=282.70, count=28, min_dur=5.5, max_dur=9.5, rule_end=71.50)
    segment_rawan("4-2", rule_end=71.36, item0_start=72.00, count=28)

    # Pair 2: Alif Maddah misaalen
    print("\n--- 4-3 & 4-4 (Alif Maddah Misaalen, 34 words) ---")
    segment_hijje("4-3", start_time=6.36, end_time=536.90, count=34, min_dur=10.0, max_dur=22.0, rule_end=6.36)
    segment_rawan("4-4", rule_end=6.50, item0_start=7.60, count=34)

    # Pair 3: Waw Maddah takhti
    print("\n--- 4-5 & 4-6 (Waw Maddah Takhti, 28 letters) ---")
    segment_hijje("4-5", start_time=75.00, end_time=284.70, count=28, min_dur=5.5, max_dur=9.5, rule_end=74.80)
    segment_rawan("4-6", rule_end=73.50, item0_start=75.95, count=28)

    # Pair 4: Waw Maddah misaalen
    print("\n--- 4-7 & 4-8 (Waw Maddah Misaalen, 28 words) ---")
    segment_hijje("4-7", start_time=7.50, end_time=468.00, count=28, min_dur=11.0, max_dur=22.0, rule_end=6.78)
    segment_rawan("4-8", rule_end=7.50, item0_start=8.24, count=28)

    # Pair 5: Ya Maddah takhti
    print("\n--- 4-9 & 4-10 (Ya Maddah Takhti, 28 letters) ---")
    segment_hijje("4-9", start_time=56.00, end_time=274.00, count=28, min_dur=5.5, max_dur=10.0, rule_end=55.76)
    segment_rawan("4-10", rule_end=56.60, item0_start=57.20, count=28)

    # Pair 6: Ya Maddah misaalen
    print("\n--- 4-11 & 4-12 (Ya Maddah Misaalen, 26 words) ---")
    segment_hijje("4-11", start_time=6.50, end_time=484.50, count=26, min_dur=12.0, max_dur=25.0, rule_end=6.00)
    segment_rawan("4-12", rule_end=6.00, item0_start=6.87, count=26)

    # Pair 7: Huroof-e-Maddah mashq
    print("\n--- 4-13 & 4-14 (Huroof-e-Maddah Mashq, 23 words) ---")
    segment_hijje("4-13", start_time=9.50, end_time=574.40, count=23, min_dur=15.0, max_dur=33.0, rule_end=8.90)
    segment_rawan("4-14", rule_end=8.84, item0_start=9.87, count=23)

    print("\nAll 14 tracks in Sabaq 4 successfully aligned!")
