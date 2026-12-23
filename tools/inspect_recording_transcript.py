import sys
import subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

path = sys.argv[1] if len(sys.argv) > 1 else 'recordings/SABAQ NO-3-1.mp3'

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')
segs, info = model.transcribe(audio, word_timestamps=True)

print(f"Transcript for {path}:")
for s in segs:
    print(f"[{s.start:6.2f}s - {s.end:6.2f}s] {s.text}")
    if s.words:
        for w in s.words:
            print(f"    {w.start:6.2f} - {w.end:6.2f}: {w.word}")
