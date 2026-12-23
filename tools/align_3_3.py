import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-3.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

start_f = int(6.70 / 0.01)
voiced = db > -35
v_idx = np.flatnonzero(voiced)
v_idx = v_idx[v_idx >= start_f]
first_v = v_idx[0]
last_v = v_idx[-1]

gaps = []
i = first_v
while i <= last_v:
    if not voiced[i]:
        j = i
        while j <= last_v and not voiced[j]:
            j += 1
        gaps.append((j - i, i, j))
        i = j
    else:
        i += 1

# 35 items -> 34 cuts
longest = sorted(gaps, key=lambda g: g[0], reverse=True)[:34]
cut = sorted(longest, key=lambda g: g[1])
bounds = [first_v] + [x for g in cut for x in (g[1], g[2])] + [last_v + 1]
segs = [[round(bounds[k]*0.01, 2), round(bounds[k+1]*0.01, 2)] for k in range(0, len(bounds), 2)]

print(f"Generated {len(segs)} segments for 3-3 (expected 35)")
assert len(segs) == 35

t33 = {
    "key": "3-3",
    "auto": False,
    "rule": [0.0, 6.70],
    "segments": segs,
    "parts": {}
}
with open("content/timings/3-3.json", "w", encoding="utf-8") as f:
    json.dump(t33, f, ensure_ascii=False, indent=1)

print("Saved content/timings/3-3.json!")
