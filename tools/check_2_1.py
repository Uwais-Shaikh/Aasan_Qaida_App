import os, sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

print("Loading Whisper model...")
model = WhisperModel('base', device='cpu', compute_type='int8')

with open('content/tracks.json', encoding='utf-8') as f:
    tracks = json.load(f)

def transcribe(path):
    if not os.path.exists(path):
        return None, 0.0
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    if len(raw) == 0:
        return "", 0.0
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(audio) / 16000.0
    segs, _ = model.transcribe(audio, beam_size=1)
    txt = ' '.join([s.text for s in segs]).strip()
    return txt, dur

key = "2-1"
items = tracks.get(key, [])
print(f"Total expected items in {key}: {len(items)}")

# check rule
rtxt, rdur = transcribe(f"web/audio/{key}/rule.mp3")
print(f"RULE ({rdur:.2f}s): {rtxt}")

# check first 8 clips and last 5 clips
for i in list(range(8)) + list(range(len(items)-5, len(items))):
    exp = items[i]['t'] if i < len(items) else '??'
    txt, dur = transcribe(f"web/audio/{key}/{i}.mp3")
    print(f"[{i:02d}] Expected: '{exp}' | Transcribed: '{txt}' ({dur:.2f}s)")
