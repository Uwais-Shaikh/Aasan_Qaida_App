import os
import sys
import json
import subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

print("Loading Whisper model...")
model = WhisperModel('base', device='cpu', compute_type='int8')

with open('content/tracks.json', encoding='utf-8') as f:
    tracks = json.load(f)

def transcribe(path):
    if not os.path.exists(path):
        return "NOT_FOUND"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    if len(raw) == 0:
        return "EMPTY"
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, beam_size=1)
    return ' '.join([s.text for s in segs]).strip()

def check_clips(key, indices):
    print(f"\n==========================================")
    print(f" AUDIT TRACK: {key}")
    print(f"==========================================")
    items = tracks.get(key, [])
    # Rule
    rtxt = transcribe(f"web/audio/{key}/rule.mp3")
    print(f" [RULE]: {rtxt}")
    for idx in indices:
        if idx >= len(items):
            continue
        exp = items[idx]['t']
        ctxt = transcribe(f"web/audio/{key}/{idx}.mp3")
        print(f" [{idx:02d}] Expected: '{exp}' -> Transcribed: '{ctxt}'")

check_clips("2-1", [0, 1, 2, 49, 50, 51, 54])
check_clips("2-2", [0, 1, 2, 50, 53, 54])
check_clips("2-3", [0, 1, 2, 31, 32, 33, 36, 42])
