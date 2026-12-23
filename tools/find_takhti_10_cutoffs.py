import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

def analyze_track_cutoff(tr, win_start, win_end):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', str(win_start), '-to', str(win_end),
        '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language="ur")
    print(f"\n--- Track {tr} ({win_start}s - {win_end}s) ---")
    for s in segs:
        print(f"  [{win_start + s.start:6.2f} - {win_start + s.end:6.2f}] {s.text}")

analyze_track_cutoff("10-1", 38.0, 52.0)
analyze_track_cutoff("10-2", 36.0, 48.0)
analyze_track_cutoff("10-3", 3.0, 15.0)
analyze_track_cutoff("10-4", 3.0, 10.0)
analyze_track_cutoff("10-5", 25.0, 38.0)
analyze_track_cutoff("10-6", 25.0, 35.0)
analyze_track_cutoff("10-7", 3.0, 12.0)
analyze_track_cutoff("10-8", 3.0, 10.0)
analyze_track_cutoff("10-9", 18.0, 30.0)
