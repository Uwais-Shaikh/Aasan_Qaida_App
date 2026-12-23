import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '77.0', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')
segs, _ = model.transcribe(audio, beam_size=1, word_timestamps=True)

words = []
for s in segs:
    for w in (s.words or []):
        words.append((round(77.0 + w.start, 2), round(77.0 + w.end, 2), w.word.strip()))

print(f"Total words transcribed: {len(words)}")
# Print words around 'زبر' or pattern
for i, w in enumerate(words):
    print(f"[{w[0]:.2f} - {w[1]:.2f}] {w[2]}")
