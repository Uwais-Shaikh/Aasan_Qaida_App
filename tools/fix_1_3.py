import subprocess
import sys
import json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

path = 'recordings/SABAQ NO-1-3.mp3'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# 1. Compute audio envelope
hop = 160 # 10ms
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

# Rule is 0.0 to 3.2s
rule_bounds = [0.4, 3.2]

# Let's find all voiced regions after 3.2s
# Minimum voice threshold: db > -38
voiced = db > -36
# Filter out short bursts < 0.15s (15 frames)
# Group into continuous utterances separated by silence >= 0.25s (25 frames)
utterances = []
in_u = False
start_f = 0
silence_cnt = 0
min_silence_frames = 20 # 0.20s

for f in range(int(3.2 / 0.01), len(voiced)):
    if voiced[f]:
        if not in_u:
            in_u = True
            start_f = f
        silence_cnt = 0
    else:
        if in_u:
            silence_cnt += 1
            if silence_cnt >= min_silence_frames:
                end_f = f - silence_cnt
                if (end_f - start_f) >= 15: # at least 0.15s
                    utterances.append((round(start_f * 0.01, 2), round(end_f * 0.01, 2)))
                in_u = False
                silence_cnt = 0

if in_u and (len(voiced) - start_f) >= 15:
    utterances.append((round(start_f * 0.01, 2), round(len(voiced) * 0.01, 2)))

print(f"Found {len(utterances)} distinct utterances in 1-3 (Expected 32):")
for i, (s, e) in enumerate(utterances):
    print(f"  [{i:02d}] {s:.2f}s - {e:.2f}s ({e-s:.2f}s)")
