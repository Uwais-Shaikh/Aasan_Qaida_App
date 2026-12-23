"""Complete, unified alignment for Takhti 7 (Tanween: Do Zabar, Do Zer, Do Pesh): Tracks 7-1 to 7-12.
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
    print("=== Aligning Sabaq 7 (Takhti 7: Tanween) ===")

    # Pair 1: Do Zabar Takhti (28 letters: اً to يًا)
    print("\n--- 7-1 & 7-2 (Do Zabar Takhti, 28 letters) ---")
    segment_hijje("7-1", start_time=49.50, end_time=220.50, count=28, min_dur=4.0, max_dur=8.5, rule_end=48.20)
    segment_rawan("7-2", rule_end=47.30, count=28)

    # Pair 2: Do Zabar Misaalen (33 words: اِذًا to جَسَدًا)
    print("\n--- 7-3 & 7-4 (Do Zabar Misaalen, 33 words) ---")
    segment_hijje("7-3", start_time=6.50, end_time=605.00, count=33, min_dur=10.0, max_dur=26.0, rule_end=5.90)
    segment_rawan("7-4", rule_end=6.10, count=33)

    # Pair 3: Do Zer Takhti (28 letters: اٍ to يٍ)
    print("\n--- 7-5 & 7-6 (Do Zer Takhti, 28 letters) ---")
    segment_hijje("7-5", start_time=19.00, end_time=178.00, count=28, min_dur=3.5, max_dur=8.0, rule_end=18.60)
    segment_rawan("7-6", rule_end=18.00, count=28)

    # Pair 4: Do Zer Misaalen (26 words: عَدَدٍ to بِغَضَبٍ)
    print("\n--- 7-7 & 7-8 (Do Zer Misaalen, 26 words) ---")
    segment_hijje("7-7", start_time=7.50, end_time=490.00, count=26, min_dur=10.0, max_dur=26.0, rule_end=5.80)
    segment_rawan("7-8", rule_end=6.20, count=26)

    # Pair 5: Do Pesh Takhti (28 letters: اٌ to يٌ)
    print("\n--- 7-9 & 7-10 (Do Pesh Takhti, 28 letters) ---")
    segment_hijje("7-9", start_time=18.00, end_time=179.20, count=28, min_dur=3.5, max_dur=8.0, rule_end=16.80)
    segment_rawan("7-10", rule_end=17.50, count=28)

    # Pair 6: Do Pesh Misaalen (35 words: اَبٌ to لُبَدٌ)
    print("\n--- 7-11 & 7-12 (Do Pesh Misaalen, 35 words) ---")
    segment_hijje("7-11", start_time=6.00, end_time=579.20, count=35, min_dur=10.0, max_dur=25.0, rule_end=4.80)
    segment_rawan("7-12", rule_end=5.10, count=35)

    print("\nAll 12 tracks in Sabaq 7 successfully aligned!")
