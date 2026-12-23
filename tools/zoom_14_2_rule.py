"""Find exact silence gaps and word boundaries for Track 14-2 (Rawaan).
"""
import os, sys, subprocess
import numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

path = "recordings/SABAQ NO-14-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

print(f"Total duration of 14-2: {len(x)/16000.0:.2f}s")

# Let's inspect energy around 8.0s to 12.0s for rule end
win = int(16000 * 0.05)
for t in np.arange(8.0, 12.5, 0.2):
    idx = int(t * 16000)
    rms = np.sqrt(np.mean(x[idx:idx+win]**2))
    print(f"t={t:5.2f}s: rms={rms:7.4f}")
