import os
import sys
import json
import re
import subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

ROOT = "c:\\Projects\\qaida-tv"
REC_DIR = os.path.join(ROOT, "recordings")
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

model = WhisperModel('base', device='cpu', compute_type='int8')

def check_track_rule(key):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(rec_path):
        return None

    # Load timing
    tpath = os.path.join(TIMINGS_DIR, f"{key}.json")
    if not os.path.exists(tpath):
        return None
    with open(tpath, encoding='utf-8') as tf:
        timing = json.load(tf)

    cur_rule = timing.get('rule')
    segs = timing.get('segments', [])
    seg0 = segs[0] if segs else None

    # Transcribe first 60 seconds
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-t', '60', '-i', rec_path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
        capture_output=True
    ).stdout
    if len(raw) == 0:
        return None
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    w_segs, _ = model.transcribe(audio, word_timestamps=True)

    intro_words = []
    rule_end = 0.0
    has_intro = False

    for s in w_segs:
        if s.words:
            for w in s.words:
                cw = re.sub(r'[^\w\s]', '', w.word.strip())
                if any(k in cw for k in ['سبق', 'تختی', 'قاعدہ', 'طریقہ', 'طریقے', 'بیان', 'پہچان', 'کہتے', 'حرکات', 'تنوین', 'سکون', 'جزم']):
                    has_intro = True
                    rule_end = max(rule_end, w.end)
                elif has_intro and w.start <= rule_end + 5.0:
                    rule_end = max(rule_end, w.end)

    expected_first = tracks[key][0]['t'] if (key in tracks and tracks[key]) else "?"
    print(f"\n[{key}] Expected Item 0: '{expected_first}' | Cur Rule: {cur_rule} | Cur Seg 0: {seg0}", flush=True)
    if has_intro:
        print(f"       -> Detected Intro up to ~{rule_end:.2f}s", flush=True)
        if seg0 and seg0[0] < rule_end - 1.0:
            print(f"       *** ERROR: Seg 0 ({seg0[0]:.2f}s) starts INSIDE intro rule! Rule leaked into items!", flush=True)
        elif cur_rule and cur_rule[1] > rule_end + 3.0:
            print(f"       *** WARNING: Rule end ({cur_rule[1]:.2f}s) may have swallowed Item 0!", flush=True)
    else:
        print(f"       -> No intro keywords detected.", flush=True)

if __name__ == '__main__':
    targets = sys.argv[1:] if len(sys.argv) > 1 else ['2-1', '2-2', '2-3', '3-1', '3-2', '3-3', '3-4']
    for t in targets:
        check_track_rule(t)
