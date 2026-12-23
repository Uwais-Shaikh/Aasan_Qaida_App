import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-2-3.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

def get_cuts_in_range(start_s, end_s, needed_cuts, thresh=-36):
    sf = int(start_s / 0.01)
    ef = int(end_s / 0.01)
    voiced = db[sf:ef] > thresh
    v_idx = np.flatnonzero(voiced)
    if len(v_idx) == 0:
        return []
    first_v = sf + v_idx[0]
    last_v = sf + v_idx[-1]

    gaps = []
    i = first_v
    while i <= last_v:
        if not (db[i] > thresh):
            j = i
            while j <= last_v and not (db[j] > thresh):
                j += 1
            gap_dur = (j - i) * 0.01
            gaps.append((gap_dur, i, j))
            i = j
        else:
            i += 1

    longest = sorted(gaps, key=lambda g: g[0], reverse=True)[:needed_cuts]
    cut = sorted(longest, key=lambda g: g[1])
    bounds = [first_v] + [x for g in cut for x in (g[1], g[2])] + [last_v + 1]
    segs = [[round(bounds[k]*0.01, 2), round(bounds[k+1]*0.01, 2)] for k in range(0, len(bounds), 2)]
    return segs

print("Segmenting Section 1: Murakkabaat (32 items, 7.0s - 101.5s)...")
segs_sec1 = get_cuts_in_range(7.0, 101.5, 31, thresh=-36)
print(f"Sec 1 segs: {len(segs_sec1)}")

print("Segmenting Section 2: Hamza shapes (4 items, 102.0s - 117.5s)...")
segs_sec2 = get_cuts_in_range(102.0, 117.5, 3, thresh=-36)
print(f"Sec 2 segs: {len(segs_sec2)}")

print("Segmenting Section 3: Hamza words (7 items, 118.0s - 165.0s)...")
segs_sec3 = get_cuts_in_range(118.0, 165.0, 6, thresh=-36)
print(f"Sec 3 segs: {len(segs_sec3)}")

all_segs = segs_sec1 + segs_sec2 + segs_sec3
print(f"TOTAL SEGS: {len(all_segs)} (expected 43)")

t23 = {
    "key": "2-3",
    "auto": False,
    "rule": [0.21, 5.94],
    "segments": all_segs,
    "parts": {}
}
with open("content/timings/2-3.json", "w", encoding="utf-8") as f:
    json.dump(t23, f, ensure_ascii=False, indent=1)

print("Saved content/timings/2-3.json!")
