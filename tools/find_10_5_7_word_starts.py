import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

def get_word_starts(tr, t_start):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, info = model.transcribe(x[int(16000*t_start):], language="ur", word_timestamps=True)
    words = []
    for s in segments:
        for w in s.words:
            words.append((round(t_start + w.start, 2), round(t_start + w.end, 2), w.word.strip()))
    return words

print("--- 10-5 Words ---")
w10_5 = get_word_starts("10-5", 36.20)
for w in w10_5:
    print(f"  {w[0]:6.2f} - {w[1]:6.2f}: {w[2]}")

print("\n--- 10-7 Words ---")
w10_7 = get_word_starts("10-7", 6.75)
for w in w10_7:
    print(f"  {w[0]:6.2f} - {w[1]:6.2f}: {w[2]}")
