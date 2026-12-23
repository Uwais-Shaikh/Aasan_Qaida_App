"""Zoom into 12-1 between 80s and 110s with 0.1s resolution.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '80', '-t', '35', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# 10ms energy
hop = 160
n = len(x) // hop
frames = x[:n * hop].reshape(n, hop)
rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

segments, _ = model.transcribe(x, language='ur', word_timestamps=True)
print("Segments in 80s-115s:")
for s in segments:
    print(f"[{80+s.start:6.2f}s -> {80+s.end:6.2f}s] {s.text}")
    if s.words:
        for w in s.words:
            print(f"   word: {80+w.start:6.2f}s -> {80+w.end:6.2f}s: '{w.word}'")

print("\nSilences (db < -35.0, dur >= 0.4s):")
in_sil = False
s_start = 0
for i, d in enumerate(db):
    t = 80.0 + i * 0.01
    if d < -35.0:
        if not in_sil:
            in_sil = True
            s_start = t
    else:
        if in_sil:
            in_sil = False
            if t - s_start >= 0.4:
                print(f"  {s_start:.2f}s -> {t:.2f}s (dur={t-s_start:.2f}s)")
