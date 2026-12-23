"""Get word-level timestamps for Track 14-2 using faster-whisper.
"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-14-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '10.0', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segments, _ = model.transcribe(x, language='ur', word_timestamps=True, condition_on_previous_text=False)
for s in segments:
    print(f"\nSEGMENT [{s.start + 10.0:6.2f}s -> {s.end + 10.0:6.2f}s]: {s.text}")
    if s.words:
        for w in s.words:
            print(f"  WORD [{w.start + 10.0:6.2f}s -> {w.end + 10.0:6.2f}s]: '{w.word}'")
