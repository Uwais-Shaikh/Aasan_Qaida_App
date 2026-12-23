"""Probe 13-3 gaps to identify exact 9 word boundaries.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-13-3.mp3"
gaps = [
  (109.92, 111.71, 110.81),
  (128.91, 130.90, 129.91),
  (147.86, 150.03, 148.94),
  (186.41, 188.36, 187.38),
  (207.11, 209.51, 208.31),
  (230.05, 231.85, 230.95),
  (260.53, 262.65, 261.59),
  (292.76, 294.63, 293.69),
  (312.40, 314.19, 313.30),
  (341.48, 343.51, 342.50),
  (381.27, 383.06, 382.16),
  (411.54, 413.61, 412.58),
  (432.39, 434.02, 433.20),
  (450.82, 452.86, 451.84)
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
