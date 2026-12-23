import sys, os, subprocess, json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-10-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

print("Transcribing 10-1 with Whisper...")
segments, info = model.transcribe(x[int(16000*45.3):], language="ur")
for s in segments:
    print(f"[{45.3 + s.start:6.2f} - {45.3 + s.end:6.2f}] {s.text}")
