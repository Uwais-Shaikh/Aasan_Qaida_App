import sys
import subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

def get_audio(start, end):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-to', str(end), '-i', 'recordings/SABAQ NO-2-3.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel('base', device='cpu', compute_type='int8')

slices = [
    (98.59, 100.94, 'Item 31 (باسطون)'),
    (102.35, 104.98, 'Slice A'),
    (104.98, 108.26, 'Slice B'),
    (108.26, 111.62, 'Slice C'),
    (111.62, 116.26, 'Slice D'),
    (116.26, 119.11, 'Slice E'),
    (119.11, 124.71, 'Slice F (أذن?)'),
    (124.71, 133.40, 'Slice G (سأل?)'),
    (133.40, 138.67, 'Slice H (قرأ?)'),
    (138.67, 146.32, 'Slice I (يؤمن?)'),
    (146.32, 156.99, 'Slice J (يؤتون?)'),
    (156.99, 163.07, 'Slice K (قرئ?)'),
]

for s, e, lbl in slices:
    aud = get_audio(s, e)
    segs, _ = model.transcribe(aud, beam_size=1)
    txt = ' '.join([s.text for s in segs])
    print(f'{lbl} [{s:.2f}-{e:.2f}]: {txt}')
