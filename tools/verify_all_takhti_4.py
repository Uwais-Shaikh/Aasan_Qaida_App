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
        return "NOT_FOUND"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    if len(raw) == 0:
        return "EMPTY"
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, beam_size=1)
    return ' '.join([s.text for s in segs]).strip()

for t in ['4-2', '4-4', '4-6', '4-8', '4-10', '4-12', '4-14']:
    items = tracks.get(t, [])
    print(f"\n=== TRACK {t} ({len(items)} items) ===")
    r = transcribe(f"web/audio/{t}/rule.mp3")
    print(f"  [RULE]: {r[:65]}...")
    # First item
    c0 = transcribe(f"web/audio/{t}/0.mp3")
    exp0 = items[0]['t'] if items else '?'
    print(f"  [00] Exp: '{exp0}' -> Clip: '{c0}'")
    # Middle item
    mid_i = len(items) // 2
    cmid = transcribe(f"web/audio/{t}/{mid_i}.mp3")
    expmid = items[mid_i]['t'] if items else '?'
    print(f"  [{mid_i:02d}] Exp: '{expmid}' -> Clip: '{cmid}'")
    # Last item
    last_i = len(items) - 1
    clast = transcribe(f"web/audio/{t}/{last_i}.mp3")
    explast = items[last_i]['t'] if items else '?'
    print(f"  [{last_i:02d}] Exp: '{explast}' -> Clip: '{clast}'")
