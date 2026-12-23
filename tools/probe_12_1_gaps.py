"""Probe speech immediately following each gap in 12-1 to identify word starts.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-1.mp3"
gaps = [
  (104.08, 105.71, 104.90), (111.13, 112.72, 111.92), (120.27, 121.78, 121.03),
  (128.54, 130.06, 129.30), (145.50, 147.21, 146.36), (154.85, 156.38, 155.62),
  (164.85, 166.38, 165.62), (180.60, 182.31, 181.45), (198.94, 200.88, 199.91),
  (209.54, 211.65, 210.59), (243.36, 245.17, 244.27), (251.51, 253.19, 252.35),
  (262.22, 263.98, 263.10), (272.86, 274.49, 273.68), (285.08, 286.91, 286.00),
  (318.14, 320.04, 319.09), (323.20, 325.15, 324.18), (351.71, 353.62, 352.66),
  (385.70, 387.69, 386.69), (411.86, 414.04, 412.95), (423.70, 425.56, 424.63),
  (443.18, 444.73, 443.96), (453.34, 455.19, 454.26), (469.68, 471.18, 470.43),
  (490.84, 492.52, 491.68), (510.02, 511.96, 510.99), (532.74, 534.79, 533.76),
  (560.17, 561.75, 560.96), (568.71, 570.38, 569.55)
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
