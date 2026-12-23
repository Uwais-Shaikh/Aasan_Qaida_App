import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

def transcribe_window(tr, start_s, end_s, lang="ur"):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', str(start_s), '-to', str(end_s),
        '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language=lang)
    for s in segs:
        print(f"  [{start_s + s.start:6.2f} - {start_s + s.end:6.2f}] {s.text}")

print("--- 10-1 around 45-65s ---")
transcribe_window("10-1", 45.0, 70.0, "ur")
print("--- 10-2 around 35-55s ---")
transcribe_window("10-2", 35.0, 55.0, "ur")
