import subprocess
import sys
import json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

with open('content/tracks.json', encoding='utf-8') as f:
    expected_items = [it['t'] for it in json.load(f)['1-3']]

with open('content/timings/1-3.json', encoding='utf-8') as f:
    old_segs = json.load(f)['segments']

# Remove glitch segment 2
segs = old_segs[:2] + old_segs[3:]

path = 'recordings/SABAQ NO-1-3.mp3'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')

print(f"Testing {len(segs)} segments against expected {len(expected_items)}:")
for i in range(len(segs)):
    s, e = segs[i]
    exp = expected_items[i] if i < len(expected_items) else "?"
    clip = x[int(s * 16000):int(e * 16000)]
    w_segs, _ = model.transcribe(clip, beam_size=1)
    txt = ' '.join([ws.text for ws in w_segs]).strip()
    print(f"[{i:02d}] Exp: '{exp}' | [{s:.2f}s - {e:.2f}s] -> '{txt}'")
