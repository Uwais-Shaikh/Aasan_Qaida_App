"""Transcribe intros of Takhti 13 tracks to locate exact rule cutoffs.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

for track in ['13-1', '13-2', '13-3', '13-4']:
    path = f"recordings/SABAQ NO-{track}.mp3"
    print(f"\n=================== Track {track} ===================")
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', '0', '-t', '70', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language='ur', word_timestamps=True)
    for s in segs:
        if s.start > 65.0:
            break
        print(f"[{s.start:6.2f}s -> {s.end:6.2f}s] {s.text}")
        if s.words:
            for w in s.words:
                if w.start < 65.0:
                    print(f"   {w.start:6.2f}s -> {w.end:6.2f}s: '{w.word}'")
