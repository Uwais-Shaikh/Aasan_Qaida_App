import subprocess, numpy as np, json
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

def segment_track(key, start_sec, count, threshold_db=-35):
    rec_path = f"recordings/SABAQ NO-{key}.mp3"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', rec_path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)

    start_frame = int(start_sec / 0.01)
    voiced = db > threshold_db
    v_idx = np.flatnonzero(voiced)
    v_idx = v_idx[v_idx >= start_frame]
    first_v = v_idx[0]
    last_v = v_idx[-1]

    gaps = []
    i = first_v
    while i <= last_v:
        if not voiced[i]:
            j = i
            while j <= last_v and not voiced[j]:
                j += 1
            gap_dur = (j - i) * 0.01
            gaps.append((gap_dur, i, j))
            i = j
        else:
            i += 1

    longest = sorted(gaps, key=lambda g: g[0], reverse=True)[:count - 1]
    cut = sorted(longest, key=lambda g: g[1])
    bounds = [first_v] + [x for g in cut for x in (g[1], g[2])] + [last_v + 1]
    segs = [[round(bounds[k]*0.01, 2), round(bounds[k+1]*0.01, 2)] for k in range(0, len(bounds), 2)]
    return segs

print("1. Slicing 3-6 (Rawaan, 29 items)...")
segs_36 = segment_track("3-6", 73.5, 29, threshold_db=-35)
assert len(segs_36) == 29
t36 = {"key": "3-6", "auto": False, "rule": [0.0, 73.50], "segments": segs_36, "parts": {}}
with open("content/timings/3-6.json", "w", encoding="utf-8") as f:
    json.dump(t36, f, ensure_ascii=False, indent=1)
print(f"3-6: {len(segs_36)} segs saved.")

print("2. Slicing 3-8 (Rawaan, 22 items)...")
segs_38 = segment_track("3-8", 6.6, 22, threshold_db=-35)
assert len(segs_38) == 22
t38 = {"key": "3-8", "auto": False, "rule": [0.0, 6.60], "segments": segs_38, "parts": {}}
with open("content/timings/3-8.json", "w", encoding="utf-8") as f:
    json.dump(t38, f, ensure_ascii=False, indent=1)
print(f"3-8: {len(segs_38)} segs saved.")

print("3. Slicing 3-10 (Rawaan, 29 items)...")
segs_310 = segment_track("3-10", 73.6, 29, threshold_db=-35)
assert len(segs_310) == 29
t310 = {"key": "3-10", "auto": False, "rule": [0.0, 73.50], "segments": segs_310, "parts": {}}
with open("content/timings/3-10.json", "w", encoding="utf-8") as f:
    json.dump(t310, f, ensure_ascii=False, indent=1)
print(f"3-10: {len(segs_310)} segs saved.")

print("4. Slicing 3-12 (Rawaan, 30 items)...")
segs_312 = segment_track("3-12", 5.8, 30, threshold_db=-35)
assert len(segs_312) == 30
t312 = {"key": "3-12", "auto": False, "rule": [0.0, 5.70], "segments": segs_312, "parts": {}}
with open("content/timings/3-12.json", "w", encoding="utf-8") as f:
    json.dump(t312, f, ensure_ascii=False, indent=1)
print(f"3-12: {len(segs_312)} segs saved.")

print("All 4 Rawaan tracks generated successfully!")
