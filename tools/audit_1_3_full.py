import subprocess
import sys
import json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

with open('content/tracks.json', encoding='utf-8') as f:
    expected_items = [it['t'] for it in json.load(f)['1-3']]

print(f"Total expected: {len(expected_items)}")
print(expected_items)

path = 'recordings/SABAQ NO-1-3.mp3'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')

# Let's inspect the existing segments in 1-3.json:
with open('content/timings/1-3.json', encoding='utf-8') as f:
    old_segs = json.load(f)['segments']

print("\n--- Testing existing 1-3.json segments with Whisper ---")
for i in range(len(expected_items)):
    s, e = old_segs[i]
    clip = x[int(s * 16000):int(e * 16000)]
    segs, _ = model.transcribe(clip, beam_size=1)
    txt = ' '.join([seg.text for seg in segs]).strip()
    print(f"[{i:02d}] Expected: '{expected_items[i]}' | Seg: [{s:.2f}s - {e:.2f}s] ({e-s:.2f}s) -> '{txt}'")
