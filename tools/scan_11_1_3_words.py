import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

def scan_track(tr, t_start):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(x) / 16000.0
    print(f"\n=== Scanning {tr} (dur={dur:.2f}s, start={t_start}s) ===")
    for t in range(int(t_start), int(dur), 20):
        t_end = min(t + 25, dur)
        clip = x[int(16000*t):int(16000*t_end)]
        segs, _ = model.transcribe(clip, language="ur")
        for s in segs:
            txt = s.text.strip()
            if len(txt) > 3:
                print(f"  [{t + s.start:6.2f} - {t + s.end:6.2f}] {txt}")

scan_track("11-3", 9.55)
