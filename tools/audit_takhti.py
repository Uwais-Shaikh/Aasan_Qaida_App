import os
import sys
import json
import subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel('base', device='cpu', compute_type='int8')

with open('content/tracks.json', encoding='utf-8') as f:
    all_tracks = json.load(f)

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

def audit_track(key):
    items = all_tracks.get(key, [])
    print(f"\n=======================================================")
    print(f" AUDIT TRACK: {key} (Total expected items: {len(items)})")
    print(f"=======================================================")
    
    # Check rule
    rule_p = f"web/audio/{key}/rule.mp3"
    rtxt, rdur = transcribe(rule_p)
    print(f" RULE ({rdur:.2f}s): {rtxt}")

    timing_p = f"content/timings/{key}.json"
    timing_data = {}
    if os.path.exists(timing_p):
        with open(timing_p, encoding='utf-8') as tf:
            timing_data = json.load(tf)
    segs = timing_data.get('segments', [])

    for i in range(len(items)):
        exp = items[i]['t']
        clip_p = f"web/audio/{key}/{i}.mp3"
        ctxt, cdur = transcribe(clip_p)
        seg_str = f"[{segs[i][0]:.2f}s - {segs[i][1]:.2f}s]" if i < len(segs) else "[no seg]"
        print(f" [{i:02d}] Expected: '{exp}' | Clip: {seg_str} ({cdur:.2f}s) -> '{ctxt}'")

if __name__ == '__main__':
    targets = sys.argv[1:] if len(sys.argv) > 1 else ['1-1']
    for t in targets:
        audit_track(t)
