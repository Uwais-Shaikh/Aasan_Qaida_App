import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

start_f = int(77.0 / 0.01)
voiced = db > -35

# Extract voiced bursts >= 0.15s
bursts = []
in_b = False
bs = 0
for idx in range(start_f, len(db)):
    if db[idx] > -35:
        if not in_b:
            bs = idx
            in_b = True
    else:
        if in_b:
            dur = (idx - bs) * 0.01
            if dur >= 0.15:
                bursts.append((bs * 0.01, idx * 0.01, dur))
            in_b = False

print(f"Total bursts found: {len(bursts)}")

# We know there are 29 letters, roughly 3 bursts each (Name, Zabar, Sound).
# Some letters might have 2 bursts if Zabar and Sound merged, or 4 if a letter has 2 syllables.
# Let's inspect the pauses between adjacent bursts.
gaps = []
for i in range(len(bursts) - 1):
    gap_dur = bursts[i+1][0] - bursts[i][1]
    gaps.append((gap_dur, bursts[i][1], bursts[i+1][0], i))

# We need 28 inter-letter cuts among these gaps!
# Let's see: taking the 28 largest gaps or finding the 28 boundaries
# Let's check the largest gaps
sorted_gaps = sorted(gaps, key=lambda g: g[0], reverse=True)
print("Top 35 largest gaps between bursts:")
for k, g in enumerate(sorted_gaps[:35]):
    print(f"  {k:02d}: dur={g[0]:.2f}s [{g[1]:.2f}s - {g[2]:.2f}s] after burst {g[3]}")
