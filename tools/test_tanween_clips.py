"""Inspect 7-2/2.mp3, 7-6/2.mp3, 7-10/2.mp3 using faster-whisper.
"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

clips = [
    ("7-2/2.mp3", "تًا"),
    ("7-6/2.mp3", "تٍ"),
    ("7-10/2.mp3", "تٌ"),
    ("7-2/3.mp3", "ثًا"),
    ("7-6/3.mp3", "ثٍ"),
    ("7-10/3.mp3", "ثٌ"),
    ("7-2/4.mp3", "جًا"),
    ("7-6/4.mp3", "جٍ"),
    ("7-10/4.mp3", "جٌ"),
    ("7-2/7.mp3", "دًا"),
    ("7-6/7.mp3", "دٍ"),
    ("7-10/7.mp3", "دٌ"),
]

for p, label in clips:
    path = f"web/audio/{p}"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language='ur', condition_on_previous_text=False)
    txt = " ".join(s.text.strip() for s in segs)
    dur = len(x) / 16000.0
    print(f"{label} ({p}, dur={dur:.2f}s): '{txt}'")
