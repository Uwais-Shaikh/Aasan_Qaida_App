"""Zoom into 65s-85s of 12-3 to find exact boundary between item 0 and item 1.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-3.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '65', '-t', '22', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# 10ms energy
hop = 160
n = len(x) // hop
frames = x[:n * hop].reshape(n, hop)
rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
for s in segs:
    print(f"[{65+s.start:6.2f}s -> {65+s.end:6.2f}s] {s.text}")
    if s.words:
        for w in s.words:
            print(f"   word: {65+w.start:6.2f}s -> {65+w.end:6.2f}s: '{w.word}'")

print("\nSilences (db < -32.0, dur >= 0.4s):")
in_sil = False
s_start = 0
for i, d in enumerate(db):
    t = 65.0 + i * 0.01
    if d < -32.0:
        if not in_sil:
            in_sil = True
            s_start = t
    else:
        if in_sil:
            in_sil = False
            if t - s_start >= 0.4:
                print(f"  {s_start:6.2f}s -> {t:6.2f}s (dur={t-s_start:4.2f}s, mid={(s_start+t)/2:6.2f}s)")
