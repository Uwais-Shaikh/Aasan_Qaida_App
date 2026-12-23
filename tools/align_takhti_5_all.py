"""Complete, unified alignment for Takhti 5 (Harakaat-e-Maddah): Tracks 5-1 to 5-12.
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

def segment_rawan(key, rule_end, count):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)

    v_idx = np.flatnonzero(db > -40)
    rule_start = round(v_idx[0] * 0.01, 2) if len(v_idx) > 0 else 0.05
    rule_bounds = [rule_start, rule_end]

    post_rule = int((rule_end + 0.3) / 0.01)
    voiced = db > -30
    v_post = np.flatnonzero(voiced[post_rule:])
    if len(v_post) == 0:
        print(f"Error in {key}: no voiced post frames")
        return
    first_v = post_rule + v_post[0]
    last_v = post_rule + v_post[-1]

    # Find silent gaps strictly between first_v and last_v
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

    if len(gaps) < count - 1:
        gaps = []
        i = first_v
        while i <= last_v:
            if not voiced[i]:
                j = i
                while j <= last_v and not voiced[j]:
                    j += 1
                dur_gap = (j - i) * 0.01
                if dur_gap >= 0.10:
                    gaps.append((dur_gap, i, j))
                i = j
            else:
                i += 1

    longest = sorted(gaps, key=lambda g: g[0], reverse=True)[: count - 1]
    chosen = sorted(longest, key=lambda g: g[1])

    # Item 0 starts slightly before first_v
    item0_start = max(rule_end, round((first_v - 15) * 0.01, 2))
    bounds = [int(item0_start / 0.01)] + [x for g in chosen for x in (g[1], g[2])] + [last_v + 15]
    segs = [[round(float(bounds[k]*0.01), 2), round(float(bounds[k+1]*0.01), 2)] for k in range(0, len(bounds), 2)]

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
    print("=== Aligning Sabaq 5 (Takhti 5: Harakaat-e-Maddah) ===")

    # Pair 1: Khada Zabar takhti (28 letters)
    print("\n--- 5-1 & 5-2 (Khada Zabar Takhti, 28 letters) ---")
    segment_hijje("5-1", start_time=35.00, end_time=199.97, count=28, min_dur=4.0, max_dur=8.0, rule_end=33.56)
    segment_rawan("5-2", rule_end=33.34, count=28)

    # Pair 2: Khada Zabar misaalen (16 words)
    print("\n--- 5-3 & 5-4 (Khada Zabar Misaalen, 16 words) ---")
    segment_hijje("5-3", start_time=5.80, end_time=325.20, count=16, min_dur=12.0, max_dur=28.0, rule_end=5.62)
    segment_rawan("5-4", rule_end=5.08, count=16)

    # Pair 3: Khadi Zer takhti (28 letters)
    print("\n--- 5-5 & 5-6 (Khadi Zer Takhti, 28 letters) ---")
    segment_hijje("5-5", start_time=32.50, end_time=200.22, count=28, min_dur=4.0, max_dur=8.0, rule_end=32.00)
    segment_rawan("5-6", rule_end=31.20, count=28)

    # Pair 4: Khadi Zer misaalen (17 words)
    print("\n--- 5-7 & 5-8 (Khadi Zer Misaalen, 17 words) ---")
    segment_hijje("5-7", start_time=6.00, end_time=351.00, count=17, min_dur=12.0, max_dur=28.0, rule_end=5.50)
    segment_rawan("5-8", rule_end=7.50, count=17)

    # Pair 5: Ulta Pesh takhti (28 letters)
    print("\n--- 5-9 & 5-10 (Ulta Pesh Takhti, 28 letters) ---")
    segment_hijje("5-9", start_time=42.00, end_time=213.00, count=28, min_dur=4.0, max_dur=8.0, rule_end=41.50)
    segment_rawan("5-10", rule_end=41.50, count=28)

    # Pair 6: Ulta Pesh misaalen (19 words)
    print("\n--- 5-11 & 5-12 (Ulta Pesh Misaalen, 19 words) ---")
    segment_hijje("5-11", start_time=7.20, end_time=503.20, count=19, min_dur=10.0, max_dur=26.0, rule_end=7.00)
    segment_rawan("5-12", rule_end=5.68, count=19)

    print("\nAll 12 tracks in Sabaq 5 successfully aligned!")
