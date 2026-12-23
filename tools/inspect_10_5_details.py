import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

path = "recordings/SABAQ NO-10-5.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

hop = 160
n = len(x) // hop
frames = x[:n * hop].reshape(n, hop)
rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

model = WhisperModel("base", device="cpu", compute_type="int8")

print("--- Testing slices around 95-102s ---")
for t in np.arange(95.0, 101.0, 1.0):
    clip = x[int(16000*t):int(16000*(t+3))]
    segs, _ = model.transcribe(clip, language="ur")
    txt = " ".join(s.text.strip() for s in segs)
    print(f"[{t:5.1f} - {t+3:5.1f}] db={db[int(t*100)]:5.1f} : {txt}")

print("\n--- Testing slices around 110-116s ---")
for t in np.arange(110.0, 116.0, 1.0):
    clip = x[int(16000*t):int(16000*(t+3))]
    segs, _ = model.transcribe(clip, language="ur")
    txt = " ".join(s.text.strip() for s in segs)
    print(f"[{t:5.1f} - {t+3:5.1f}] db={db[int(t*100)]:5.1f} : {txt}")
