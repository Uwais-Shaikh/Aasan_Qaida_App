import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

path = "recordings/SABAQ NO-10-3.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
dur = len(x) / 16000.0

model = WhisperModel("base", device="cpu", compute_type="int8")

# Step across in 20s windows with 5s overlap
print(f"Scanning 10-3 (dur={dur:.2f}s)...")
for t in range(5, int(dur), 15):
    t_end = min(t + 20, dur)
    clip = x[int(16000*t):int(16000*t_end)]
    segs, _ = model.transcribe(clip, language="ur")
    for s in segs:
        txt = s.text.strip()
        if len(txt) > 3:
            print(f"  [{t + s.start:6.2f} - {t + s.end:6.2f}] {txt}")
