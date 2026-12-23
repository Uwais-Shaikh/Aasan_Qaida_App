import subprocess, numpy as np, json
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

def segment_hijje_sequential(key, start_time, end_time, count, min_dur, max_dur, rule_end):
    rec_path = f"recordings/SABAQ NO-{key}.mp3"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', rec_path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)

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
    t = {
        "key": key,
        "auto": False,
        "rule": [0.0, rule_end],
        "segments": segs,
        "parts": {}
    }
    with open(f"content/timings/{key}.json", "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    print(f"Generated {count} segments for {key} (rule: [0.0, {rule_end}])")
    return segs

print("1. Segmenting 3-5 (Zer letters Hijje, 29 items)...")
segment_hijje_sequential("3-5", start_time=75.50, end_time=193.50, count=29, min_dur=3.2, max_dur=5.0, rule_end=74.50)

print("2. Segmenting 3-7 (Zer words Hijje, 22 items)...")
segment_hijje_sequential("3-7", start_time=6.60, end_time=312.00, count=22, min_dur=9.0, max_dur=18.0, rule_end=6.50)

print("3. Segmenting 3-9 (Pesh letters Hijje, 29 items)...")
segment_hijje_sequential("3-9", start_time=74.50, end_time=191.00, count=29, min_dur=3.2, max_dur=5.2, rule_end=73.80)

print("4. Segmenting 3-11 (Pesh words Hijje, 30 items)...")
segment_hijje_sequential("3-11", start_time=6.40, end_time=478.00, count=30, min_dur=10.0, max_dur=20.0, rule_end=6.20)

print("All Hijje tracks in Sabaq 3 generated successfully!")
