"""Inspect between 52.0s and 60.0s for Word 11 (سُنْۢبُلَةٍ) and Word 12 (حِلٌّۢ بِهٰذَا).
"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-14-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '51.0', '-t', '11.0', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segments, _ = model.transcribe(x, language='ur', word_timestamps=True)
for s in segments:
    print(f"[{s.start+51.0:.2f}s -> {s.end+51.0:.2f}s] {s.text}")
    for w in s.words:
        print(f"  [{w.start+51.0:.2f}s -> {w.end+51.0:.2f}s] {w.word}")

win = int(16000 * 0.05)
for t in np.arange(54.0, 58.5, 0.2):
    idx = int((t - 51.0) * 16000)
    rms = np.sqrt(np.mean(x[idx:idx+win]**2))
    print(f"t={t:5.2f}s: rms={rms:7.4f}")
