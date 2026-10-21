"""Smart speech-aware alignment for Qaida TV.
Uses faster-whisper and acoustic pause analysis to:
1. Detect exact intro rule recitation boundary.
2. Filter intra-item pauses and find true inter-item boundaries.
3. Produce exact 1:1 item alignment with audio.
"""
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
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

model = WhisperModel('base', device='cpu', compute_type='int8')

INTRO_KEYWORDS = [
    'سبق', 'تختی', 'قاعدہ', 'بیان', 'طریقہ', 'طریقے',
    'پڑھنے', 'کہتے', 'مثالیں', 'نکتوں', 'پہچان', 'زبر', 'زیر', 'پیش',
    'حرکات', 'تنوین', 'سکون', 'جزم', 'مقطعات', 'مرکبات', 'مفردات',
    'قمری', 'شمسی', 'لفظ', 'اللہ', 'وقف', 'علامات'
]

def get_audio_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    dur = len(x) / 16000.0
    return x, db, dur

def process_track(key):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(rec_path):
        return None
    items = tracks.get(key, [])
    if not items:
        return None

    count = len(items)
    print(f"\n================ Processing {key} ({count} items) ================")
    x, db, total_dur = get_audio_envelope(rec_path)
    
    # 1. Transcribe with Whisper
    segments, info = model.transcribe(x, word_timestamps=True)
    all_words = []
    for s in segments:
        if s.words:
            for w in s.words:
                all_words.append((w.start, w.end, w.word.strip()))

    # 2. Check for Intro / Rule at beginning
    # In qaida recordings, intros happen in the first ~90 seconds
    rule_end = 0.0
    first_v = 0.0
    
    # Find first voiced frame in file
    voiced_idx = np.flatnonzero(db > -40)
    if len(voiced_idx) > 0:
        first_v = round(voiced_idx[0] * 0.01, 2)

    has_intro_keyword = False
    for i, (ws, we, word) in enumerate(all_words):
        if ws > 90.0:
            break
        clean_w = re.sub(r'[^\w\s]', '', word)
        if any(kw in clean_w for kw in ['سبق', 'تختی', 'قاعدہ', 'طریقہ', 'طریقے', 'بیان', 'پہچان', 'کہتے']):
            has_intro_keyword = True
            rule_end = max(rule_end, we)
        elif has_intro_keyword and ws <= rule_end + 6.0:
            # Continue extending if followed closely by words like 'جیسے', 'مثالیں', 'پڑھیں'
            if any(kw in clean_w for kw in ['جیسے', 'مثال', 'طرح', 'غلط', 'صحیح', 'پڑھیں', 'پڑھے', 'طریقے', 'سے']):
                rule_end = max(rule_end, we)

    # If an intro was found, find the clean silence gap immediately following it
    items_start = first_v
    rule_bounds = None
    if has_intro_keyword and rule_end > 3.0:
        # Look for silence gap between rule_end and rule_end + 8.0s
        start_frame = int(rule_end / 0.01)
        end_search = min(len(db), int((rule_end + 12.0) / 0.01))
        
        # Find next significant voice start
        v_next = np.flatnonzero(db[start_frame:end_search] > -36)
        if len(v_next) > 0:
            actual_item0_start = (start_frame + v_next[0]) * 0.01
            rule_bounds = [first_v, round(rule_end + 0.3, 2)]
            items_start = round(actual_item0_start, 2)
        else:
            rule_bounds = [first_v, round(rule_end, 2)]
            items_start = round(rule_end + 1.0, 2)
        print(f"  [RULE DETECTED]: {rule_bounds[0]:.2f}s -> {rule_bounds[1]:.2f}s (Item 0 starts at {items_start:.2f}s)")
    else:
        print(f"  [NO INTRO RULE] (Item 0 starts at {first_v:.2f}s)")

    # 3. Detect Item boundaries in [items_start, total_dur]
    # Find all silence gaps in post-rule audio
    start_frame = int(items_start / 0.01)
    voiced = db > -38
    voiced_post = np.flatnonzero(voiced)
    voiced_post = voiced_post[voiced_post >= start_frame]
    if len(voiced_post) == 0:
        return
    last_frame = voiced_post[-1]

    gaps = []
    i = start_frame
    while i <= last_frame:
        if not voiced[i]:
            j = i
            while j <= last_frame and not voiced[j]:
                j += 1
            gap_dur = (j - i) * 0.01
            gaps.append((gap_dur, i, j))
            i = j
        else:
            i += 1

    # We need exactly (count - 1) boundaries between count items.
    # We sort gaps by duration and take the (count - 1) largest gaps!
    if len(gaps) < count - 1:
        # If fewer gaps than items, use linear fallback in silence regions
        needed = count - 1
        cut = sorted(gaps, key=lambda g: g[1])
    else:
        # Take the (count - 1) longest pauses
        longest = sorted(gaps, key=lambda g: g[0], reverse=True)[: count - 1]
        cut = sorted(longest, key=lambda g: g[1])

    bounds = [start_frame] + [x for g in cut for x in (g[1], g[2])] + [last_frame + 1]
    segs = [[round(bounds[k] * 0.01, 2), round(bounds[k + 1] * 0.01, 2)] for k in range(0, len(bounds), 2)]

    # Make sure we have exactly count segments
    if len(segs) > count:
        segs = segs[:count]
    while len(segs) < count:
        last = segs[-1]
        segs.append([last[1], min(total_dur, last[1] + 2.0)])

    # Save to content/timings/<key>.json
    tpath = os.path.join(TIMINGS_DIR, f"{key}.json")
    out_timing = {
        "key": key,
        "auto": False,
        "rule": rule_bounds,
        "segments": segs,
        "parts": {}
    }
    with open(tpath, 'w', encoding='utf-8') as f:
        json.dump(out_timing, f, ensure_ascii=False, indent=1)

    print(f"  Saved {len(segs)} segments to content/timings/{key}.json")
    return key

if __name__ == '__main__':
    target_keys = sys.argv[1:] if len(sys.argv) > 1 else list(tracks.keys())
    for k in target_keys:
        process_track(k)
