"""Zoom into rule cutoffs for 13-1 and 13-3.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

print("=== Checking 13-1 around 60s-80s ===")
path1 = "recordings/SABAQ NO-13-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '60', '-t', '20', '-i', path1,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
for s in segs:
    print(f"[{60+s.start:6.2f}s -> {60+s.end:6.2f}s] {s.text}")
    if s.words:
        for w in s.words:
            print(f"   {60+w.start:6.2f}s -> {60+w.end:6.2f}s: '{w.word}'")

print("\n=== Checking 13-3 around 65s-90s ===")
path3 = "recordings/SABAQ NO-13-3.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '65', '-t', '25', '-i', path3,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
for s in segs:
    print(f"[{65+s.start:6.2f}s -> {65+s.end:6.2f}s] {s.text}")
    if s.words:
        for w in s.words:
            print(f"   {65+w.start:6.2f}s -> {65+w.end:6.2f}s: '{w.word}'")
