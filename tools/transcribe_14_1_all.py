"""Transcribe 14-1 using faster-whisper from 51.6s onwards.
"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-14-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '51.6', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

print(f"Loaded {len(x)/16000.0:.2f}s of audio, transcribing...")

segments, _ = model.transcribe(
    x,
    language='ur',
    beam_size=3,
    vad_filter=True,
    vad_parameters=dict(min_silence_duration_ms=800)
)

for s in segments:
    print(f"[{s.start+51.6:6.2f}s -> {s.end+51.6:6.2f}s] {s.text}")
