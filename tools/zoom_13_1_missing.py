"""Find missing boundaries in 13-1.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-13-1.mp3"

def transcribe_window(ss, t):
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(t), '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
    for s in segs:
        print(f"[{ss+s.start:6.2f}s -> {ss+s.end:6.2f}s] {s.text}")

print("--- Checking 1->2 (around 135s-160s) ---")
transcribe_window(135, 25)

print("\n--- Checking 3->4 (around 225s-250s) ---")
transcribe_window(225, 25)

print("\n--- Checking 5->6 (around 300s-320s) ---")
transcribe_window(300, 20)
