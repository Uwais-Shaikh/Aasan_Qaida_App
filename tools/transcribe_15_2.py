"""Transcribe 15-2 using faster-whisper.
"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-15-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segments, _ = model.transcribe(x, language='ur', word_timestamps=True)
for s in segments:
    print(f"[{s.start:6.2f}s -> {s.end:6.2f}s] {s.text}")
