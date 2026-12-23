import sys, subprocess, numpy as np

path = "recordings/SABAQ NO-14-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

win = int(16000 * 0.02)
for t in np.arange(9.8, 10.5, 0.05):
    idx = int(t * 16000)
    rms = np.sqrt(np.mean(x[idx:idx+win]**2))
    print(f"t={t:5.2f}s: rms={rms:7.4f}")
