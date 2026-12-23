import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel('base', device='cpu', compute_type='int8')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-4.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segs, _ = model.transcribe(audio, beam_size=1, word_timestamps=True)
words = []
for s in segs:
    for w in (s.words or []):
        if w.start >= 6.8:  # after rule
            words.append((round(w.start, 2), round(w.end, 2), w.word.strip()))

print(f"Total words found after rule: {len(words)}")
for i, w in enumerate(words):
    print(f"[{i:02d}] {w[0]:.2f}s - {w[1]:.2f}s: {w[2]}")
