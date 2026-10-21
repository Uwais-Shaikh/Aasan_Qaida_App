import speech_recognition as sr
import subprocess
import numpy as np
import json
import os
import glob
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
r = sr.Recognizer()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC_DIR = os.path.join(ROOT, "recordings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

print(f"Loaded {len(tracks)} tracks from tracks.json")

def get_audio_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = int(16000 * 0.01)
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    return x, db, len(x) / 16000.0

def find_speech_pauses(db, min_pause_sec=0.7):
    valid_db = db[db > -75]
    if len(valid_db) == 0:
        valid_db = db
    floor = np.percentile(valid_db, 10)
    peak = np.percentile(valid_db, 95)
    voiced = db > floor + 0.35 * (peak - floor)
    
    idx = np.flatnonzero(voiced)
    if len(idx) == 0:
        return [], 0, 0
    first_v, last_v = idx[0], idx[-1]
    
    pauses = []
    i = first_v
    while i <= last_v:
        if not voiced[i]:
            j = i
            while j <= last_v and not voiced[j]:
                j += 1
            dur = (j - i) * 0.01
            if dur >= min_pause_sec:
                pauses.append((round(i * 0.01, 2), round(j * 0.01, 2), round(dur, 2)))
            i = j
        else:
            i += 1
    return pauses, round(first_v * 0.01, 2), round(last_v * 0.01, 2)

# Test on a few keys
for key in ['1-1', '2-1', '3-1', '3-2', '16-1', '16-2']:
    mp3 = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(mp3):
        continue
    _, db, dur = get_audio_envelope(mp3)
    pauses, first_v, last_v = find_speech_pauses(db, min_pause_sec=0.7)
    item_count = len(tracks.get(key, []))
    print(f"\n--- Track {key} (Total dur: {dur:.2f}s, Items: {item_count}) ---")
    print(f"First voice: {first_v}s, Last voice: {last_v}s, Pauses >= 0.7s: {len(pauses)}")
    print("First 5 pauses:", pauses[:5])
