import os
import sys
import json
import subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

model = WhisperModel('base', device='cpu', compute_type='int8')

with open('content/tracks.json', encoding='utf-8') as f:
    tracks = json.load(f)

def test_track(key, max_items=10):
    expected = [it['t'] for it in tracks.get(key, [])]
    print(f"\n=== Testing {key} (total items: {len(expected)}) ===")
    
    # Check rule
    rule_path = f"web/audio/{key}/rule.mp3"
    if os.path.exists(rule_path):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', rule_path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        if len(raw) > 0:
            audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            segs, _ = model.transcribe(audio)
            txt = ' '.join([s.text for s in segs]).strip()
            print(f"  [RULE AUDIO]: {txt}")
    else:
        print("  [RULE AUDIO]: NONE")

    # Check items
    for i in range(min(max_items, len(expected))):
        p = f"web/audio/{key}/{i}.mp3"
        if not os.path.exists(p):
            print(f"  Item [{i}] {expected[i]}: FILE MISSING")
            continue
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        if len(raw) == 0:
            print(f"  Item [{i}] {expected[i]}: EMPTY AUDIO")
            continue
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        segs, _ = model.transcribe(audio)
        txt = ' '.join([s.text for s in segs]).strip()
        print(f"  Item [{i}] expected '{expected[i]}': transcribed '{txt}'")

if __name__ == '__main__':
    keys = sys.argv[1:] if len(sys.argv) > 1 else ['1-1', '1-2', '2-1', '16-1', '16-2']
    for k in keys:
        test_track(k)
