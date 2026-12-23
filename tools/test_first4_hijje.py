import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel('base', device='cpu', compute_type='int8')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

def transcribe(s, e):
    sf = int(s * 16000)
    ef = int(e * 16000)
    segs, _ = model.transcribe(x[sf:ef], beam_size=1)
    return ' '.join([seg.text for seg in segs]).strip()

# Let's check candidate segments
# Letter 0: Hamza zabar a: [78.4, 82.8]
# Letter 1: Baa zabar ba: [83.1, 87.5]
# Letter 2: Taa zabar ta: [88.1, 92.2]
# Letter 3: Thaa zabar tha: [92.6, 96.6]
# Let's test these first 4:
for idx, (s, e) in enumerate([(78.4, 82.8), (83.1, 87.5), (88.1, 92.2), (92.6, 96.6)]):
    txt = transcribe(s, e)
    print(f"[{idx}] ({s}-{e}) -> '{txt}'")
