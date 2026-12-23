import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

def get_audio(path, max_sec=90):
    cmd = ['ffmpeg', '-v', 'error']
    if max_sec:
        cmd += ['-t', str(max_sec)]
    cmd += ['-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    if len(raw) == 0:
        return np.array([], dtype=np.float32)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

tracks = sys.argv[1:] if len(sys.argv) > 1 else ['8-1', '8-2', '8-3', '8-4', '8-5', '8-6', '8-7', '8-8']

for track in tracks:
    path = f'recordings/SABAQ NO-{track}.mp3'
    print(f"\n==================== TRACK {track} ====================", flush=True)
    x = get_audio(path, 80)
    if len(x) == 0:
        print(f"Missing audio for {track}", flush=True)
        continue
    segments, info = model.transcribe(x, language=None)
    for s in segments:
        print(f"  [{s.start:6.2f} - {s.end:6.2f}] {s.text}", flush=True)
