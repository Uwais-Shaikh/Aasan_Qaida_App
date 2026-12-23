import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

path = "recordings/SABAQ NO-10-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe(x[int(16000*45.3):], language="ur", word_timestamps=True)

words_info = []
for s in segments:
    for w in s.words:
        t_w = 45.3 + w.start
        words_info.append((t_w, 45.3 + w.end, w.word))

print(f"Total words found: {len(words_info)}")
for i, w in enumerate(words_info):
    print(f"  {w[0]:6.2f} - {w[1]:6.2f}: {w[2]}")
