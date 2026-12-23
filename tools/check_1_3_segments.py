import subprocess
import sys
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

path = 'recordings/SABAQ NO-1-3.mp3'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')

# Let's inspect small windows:
windows = [
    (3.0, 5.0, "Item 0: Laam"),
    (5.0, 6.7, "Item 1: Baa"),
    (6.7, 8.1, "Item 2: Ain"),
    (8.1, 9.4, "Item 3: Haa"),
    (9.4, 10.8, "Item 4: Jeem"),
    (10.8, 12.2, "Item 5: Raa"),
    (12.2, 13.6, "Item 6: Saa"),
    (13.6, 15.2, "Item 7: Seen"),
    (15.2, 16.7, "Item 8: Sheen"),
]

for s, e, desc in windows:
    clip = x[int(s * 16000):int(e * 16000)]
    segs, _ = model.transcribe(clip, beam_size=1)
    txt = ' '.join([seg.text for seg in segs]).strip()
    print(f"{s:.2f} - {e:.2f} ({desc}): '{txt}'")
