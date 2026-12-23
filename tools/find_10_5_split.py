import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

path = "recordings/SABAQ NO-10-5.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel("base", device="cpu", compute_type="int8")

for t in range(85, 115, 5):
    clip = x[int(16000*t):int(16000*(t+7))]
    res, _ = model.transcribe(clip, language="ur")
    print(f"[{t:3d}s - {t+7:3d}s]: {' '.join(r.text for r in res)}")
