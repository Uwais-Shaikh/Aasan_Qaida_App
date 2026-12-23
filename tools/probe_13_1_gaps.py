"""Probe 13-1 gaps to identify exact 8 word boundaries.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-13-1.mp3"
gaps = [
  (87.97, 89.63, 88.80),
  (104.25, 105.79, 105.02),
  (154.01, 155.63, 154.82),
  (192.44, 193.95, 193.19),
  (202.68, 204.31, 203.50),
  (262.22, 264.14, 263.18),
  (280.14, 282.11, 281.12),
  (287.33, 288.78, 288.06),
  (293.92, 295.41, 294.67),
  (309.00, 310.54, 309.77),
  (315.88, 317.51, 316.69),
  (361.23, 362.72, 361.98),
  (367.46, 368.95, 368.20)
]

for s_start, s_end, mid in gaps:
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-ss', str(s_end), '-t', '5.0', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(x, language='ur')
    text = "".join(s.text for s in segs).strip()
    print(f"Gap at {mid:6.2f}s -> speech after: '{text}'")
