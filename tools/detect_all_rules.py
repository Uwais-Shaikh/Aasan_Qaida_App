import speech_recognition as sr
import subprocess
import numpy as np
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
r = sr.Recognizer()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC_DIR = os.path.join(ROOT, "recordings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

def get_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = int(16000 * 0.01)
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    return x, db, len(x) / 16000.0

def find_candidate_pauses(db):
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
            if dur >= 0.5:
                pauses.append((round(i * 0.01, 2), round(j * 0.01, 2), round(dur, 2)))
            i = j
        else:
            i += 1
    return pauses, round(first_v * 0.01, 2), round(last_v * 0.01, 2)

INTRO_KEYWORDS = ['سبق', 'نمبر', 'تختی', 'قاعدہ', 'بیان', 'کہتے', 'طریقہ', 'حروف', 'حرکات', 'مدہ', 'لین', 'تنوین', 'سکون', 'جزم', 'قلقلہ', 'تشدید', 'اظہار', 'اخفاء', 'ادغام', 'اقلاب', 'غنہ', 'شفوی', 'قمری', 'شمسی', 'وقف', 'آیت']

def test_detect_track(key):
    mp3 = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(mp3):
        return None
    _, db, dur = get_envelope(mp3)
    pauses, first_v, last_v = find_candidate_pauses(db)
    
    # Check intervals before pauses up to 70 seconds
    last_intro_pause = None
    for p_start, p_end, p_dur in pauses:
        if p_start > 70.0:
            break
        # Transcribe audio segment before this pause
        seg_s = max(first_v, p_start - 6.0)
        seg_e = p_start
        if seg_e - seg_s < 1.0:
            continue
        wav = f"tmp_{key}_{int(p_start)}.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(seg_s), '-to', str(seg_e), '-i', mp3, wav], check=True)
        with sr.AudioFile(wav) as src:
            aud = r.record(src)
        try:
            txt = r.recognize_google(aud, language='ur')
        except:
            txt = ''
        if os.path.exists(wav):
            os.remove(wav)
            
        is_intro = any(kw in txt for kw in INTRO_KEYWORDS)
        if is_intro:
            last_intro_pause = (p_start, p_end, txt)
            
    if last_intro_pause:
        print(f"Track {key:5s}: Intro detected from {first_v}s to {last_intro_pause[0]}s | Next speech at {last_intro_pause[1]}s | Text snippet: \"{last_intro_pause[2]}\"")
        return {
            "key": key,
            "has_rule": True,
            "rule": [first_v, last_intro_pause[0]],
            "item0_start": last_intro_pause[1]
        }
    else:
        print(f"Track {key:5s}: No intro detected (starts at {first_v}s)")
        return {
            "key": key,
            "has_rule": False,
            "item0_start": first_v
        }

for k in ['1-1', '2-1', '3-1', '4-1', '5-1', '6-1', '7-1', '8-1', '9-1', '10-1', '16-1', '16-2']:
    test_detect_track(k)
