"""Transcribe first 90s of Takhti 12 tracks to locate rule cutoffs using faster_whisper.
"""
import os, sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

for track in ['12-1', '12-2', '12-3', '12-4']:
    path = f"recordings/SABAQ NO-{track}.mp3"
    print(f"\n=================== Track {track} ===================")
    # Extract first 120s
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', '0', '-t', '120', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _ = model.transcribe(x, language='ur')
    for s in segments:
        print(f"[{s.start:6.2f}s -> {s.end:6.2f}s] {s.text}")
