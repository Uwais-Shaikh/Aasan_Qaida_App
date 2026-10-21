import speech_recognition as sr
import subprocess
import numpy as np
import json
import os
import glob
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')

ROOT = "c:\\Projects\\qaida-tv"
REC_DIR = os.path.join(ROOT, "recordings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

INTRO_KEYWORDS = [
    'سبق', 'نمبر', 'تختی', 'قاعدہ', 'بیان', 'کہتے', 'طریقہ', 'طریقے',
    'حروف', 'مثالیں', 'ہجے', 'رواں', 'حرکات', 'زبر', 'زیر', 'پیش',
    'مدہ', 'لین', 'تنوین', 'سکون', 'جزم', 'قلقلہ', 'تشدید', 'اظہار',
    'اخفاء', 'ادغام', 'اقلاب', 'غنہ', 'شفوی', 'قمری', 'شمسی', 'وقف', 'آیت'
]

def get_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = int(16000 * 0.01)
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    return x, db, len(x) / 16000.0

def find_pauses(db, min_pause_sec=0.45):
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
    return pauses, round(first_v * 0.01, 2), round(last_v * 0.01, 2), voiced

def detect_track_rule_and_segments(key):
    # Already verified 16-1 and 16-2, skip or re-read
    if key in ['16-1']:
        return None

    mp3 = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(mp3):
        return None

    items = tracks.get(key, [])
    if not items:
        return None

    x, db, total_dur = get_envelope(mp3)
    pauses, first_v, last_v, voiced = find_pauses(db, min_pause_sec=0.45)
    if not pauses:
        return None

    r = sr.Recognizer()
    last_intro_pause = None

    # Scan pauses up to 70s
    for p_start, p_end, p_dur in pauses:
        if p_start > 70.0:
            break
        seg_s = max(first_v, p_start - 6.0)
        seg_e = p_start
        if seg_e - seg_s < 0.8:
            continue

        wav = f"temp_{key.replace('-','_')}_{int(p_start*10)}.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(seg_s), '-to', str(seg_e), '-i', mp3, wav], check=True)
        try:
            with sr.AudioFile(wav) as src:
                aud = r.record(src)
            try:
                txt = r.recognize_google(aud, language='ur')
            except:
                txt = r.recognize_google(aud, language='ar')
        except:
            txt = ''
        finally:
            if os.path.exists(wav):
                try: os.remove(wav)
                except: pass

        if any(kw in txt for kw in INTRO_KEYWORDS):
            last_intro_pause = (p_start, p_end, txt)

    has_rule = bool(last_intro_pause)
    if has_rule:
        rule_bounds = [first_v, last_intro_pause[0]]
        items_start_sec = last_intro_pause[1]
    else:
        rule_bounds = None
        items_start_sec = first_v

    # Now cut segments for len(items) in [items_start_sec, last_v]
    start_frame = int(items_start_sec / 0.01)
    post_voiced = np.flatnonzero(voiced)
    post_voiced = post_voiced[post_voiced >= start_frame]
    if len(post_voiced) == 0:
        first_item_frame = start_frame
    else:
        first_item_frame = post_voiced[0]

    last_item_frame = np.flatnonzero(voiced)[-1]

    # Find gaps in this region
    gaps = []
    i = first_item_frame
    while i <= last_item_frame:
        if not voiced[i]:
            j = i
            while j <= last_item_frame and not voiced[j]:
                j += 1
            gaps.append((j - i, i, j))
            i = j
        else:
            i += 1

    count = len(items)
    cut = sorted(sorted(gaps, reverse=True)[: max(count - 1, 0)], key=lambda g: g[1])
    bounds = [first_item_frame] + [x for g in cut for x in (g[1], g[2])] + [last_item_frame + 1]
    segs = [[round(bounds[k] * 0.01, 2), round(bounds[k + 1] * 0.01, 2)] for k in range(0, len(bounds), 2)]

    out_timing = {
        "key": key,
        "auto": False,
        "rule": rule_bounds,
        "segments": segs,
        "parts": {}
    }
    
    tpath = os.path.join(TIMINGS_DIR, f"{key}.json")
    with open(tpath, 'w', encoding='utf-8') as f:
        json.dump(out_timing, f, ensure_ascii=False, indent=1)

    r_msg = f"[RULE {rule_bounds[0]}-{rule_bounds[1]}s]" if has_rule else "[NO RULE]"
    print(f"Track {key:5s}: {len(segs)} items {r_msg} (Items from {items_start_sec:.2f}s to {round(last_item_frame*0.01,2)}s)")
    return key, has_rule

if __name__ == '__main__':
    keys_to_process = sorted(list(tracks.keys()), key=lambda x: [int(c) if c.isdigit() else c for c in re.split(r'(\d+)', x)])
    print(f"Processing {len(keys_to_process)} tracks with ThreadPoolExecutor...")
    
    with ThreadPoolExecutor(max_workers=6) as executor:
        results = list(executor.map(detect_track_rule_and_segments, keys_to_process))
        
    print("All tracks processed!")
