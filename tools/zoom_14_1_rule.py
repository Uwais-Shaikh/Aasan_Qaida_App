"""Zoom into 50.0s to 54.0s for 14-1 to find exact rule cutoff.
"""
import sys, subprocess, numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
path = "recordings/SABAQ NO-14-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '49.0', '-t', '5.0', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

win = int(16000 * 0.05)
for t in np.arange(49.5, 53.5, 0.1):
    idx = int((t - 49.0) * 16000)
    rms = np.sqrt(np.mean(x[idx:idx+win]**2))
    print(f"t={t:5.2f}s: rms={rms:7.4f}")
