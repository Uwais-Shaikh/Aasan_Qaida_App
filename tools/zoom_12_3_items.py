"""Pinpoint exact transitions in 12-3.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-3.mp3"

def transcribe_range(start_t, dur_t):
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', str(start_t), '-t', str(dur_t), '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
    for s in segs:
        print(f"[{start_t+s.start:6.2f}s -> {start_t+s.end:6.2f}s] {s.text}")

print("--- Checking 0 -> 1 transition (around 70s-85s) ---")
transcribe_range(70, 20)

print("\n--- Checking 1 -> 2 transition (around 120s-132s) ---")
transcribe_range(120, 12)

print("\n--- Checking 2 -> 3 transition (around 180s-192s) ---")
transcribe_range(180, 12)

print("\n--- Checking 3 -> 4 transition (around 230s-240s) ---")
transcribe_range(230, 10)

print("\n--- Checking 4 -> 5 transition (around 285s-295s) ---")
transcribe_range(285, 10)

print("\n--- Checking 5 -> 6 transition (around 335s-345s) ---")
transcribe_range(335, 10)

print("\n--- Checking 6 -> 7 transition (around 398s-410s) ---")
transcribe_range(398, 12)

print("\n--- Checking 7 -> 8 transition (around 460s-470s) ---")
transcribe_range(460, 10)

print("\n--- Checking 8 -> 9 transition (around 505s-518s) ---")
transcribe_range(505, 13)

print("\n--- Checking 9 -> 10 transition (around 570s-582s) ---")
transcribe_range(570, 12)

print("\n--- Checking 10 -> 11 transition (around 605s-616s) ---")
transcribe_range(605, 11)

print("\n--- Checking 11 -> 12 transition (around 670s-680s) ---")
transcribe_range(670, 10)

print("\n--- Checking 12 -> 13 transition (around 720s-732s) ---")
transcribe_range(720, 12)

print("\n--- Checking end of 13 (around 765s-776s) ---")
transcribe_range(765, 11)
