import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

for key in ['8-5', '8-7']:
    path = f"recordings/SABAQ NO-{key}.mp3"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    print(f"\n==================== TRACK {key} (dur: {len(x)/16000:.2f}s) ====================", flush=True)
    segments, _ = model.transcribe(x, language=None)
    for s in segments:
        print(f"[{s.start:6.2f} - {s.end:6.2f}] {s.text}", flush=True)
