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

def transcribe_file(path):
    if not os.path.exists(path):
        return None
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
        capture_output=True
    ).stdout
    if len(raw) == 0:
        return ""
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, beam_size=1)
    return ' '.join([s.text for s in segs]).strip()

def check_track(track_key, max_items=5):
    expected = [it['t'] for it in tracks.get(track_key, [])]
    print(f"\n==========================================")
    print(f" TRACK: {track_key} (Expected items: {len(expected)})")
    print(f"==========================================")

    # Check rule
    rule_p = f"web/audio/{track_key}/rule.mp3"
    if os.path.exists(rule_p):
        txt = transcribe_file(rule_p)
        print(f" [RULE]: {txt}")
    else:
        print(f" [RULE]: None")

    # Check each item
    for i in range(min(max_items, len(expected))):
        exp = expected[i]
        p = f"web/audio/{track_key}/{i}.mp3"
        txt = transcribe_file(p)
        print(f"  [{i:02d}] Expected: '{exp}' | Transcribed: '{txt}'")


if __name__ == '__main__':
    targets = sys.argv[1:] if len(sys.argv) > 1 else ['1-1']
    for t in targets:
        check_track(t)
