import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

tracks = ["11-1", "11-2", "11-3", "11-4"]

for tr in tracks:
    path = f"recordings/SABAQ NO-{tr}.mp3"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(x) / 16000.0
    print(f"\n==================== Track {tr} ({dur:.2f}s) ====================")
    clip = x[:int(16000 * min(80.0, dur))]
    segs, info = model.transcribe(clip, language="ur")
    for s in segs:
        if s.start > 70.0:
            break
        print(f"  [{s.start:6.2f} - {s.end:6.2f}] {s.text}")
