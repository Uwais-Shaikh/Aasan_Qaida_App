"""Alignment and segmentation for Takhti 4 (Huroof-e-Maddah): 4-1 to 4-14.
"""
import os, sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ROOT = "c:\\Projects\\qaida-tv"
REC_DIR = os.path.join(ROOT, "recordings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

# Exact rule end times determined from Whisper transcription
RULE_ENDS = {
    '4-1': 71.50,
    '4-2': 71.10,
    '4-3': 6.36,
    '4-4': 6.50,
    '4-5': 74.80,
    '4-6': 73.90,
    '4-7': 6.78,
    '4-8': 7.50,
    '4-9': 56.40,
    '4-10': 56.72,
    '4-11': 6.00,
    '4-12': 6.00,
    '4-13': 8.90,
    '4-14': 8.84,
}

def get_audio_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160  # 10ms frame
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    dur = len(x) / 16000.0
    return x, db, dur

def align_track(key):
    rec_path = os.path.join(REC_DIR, f"SABAQ NO-{key}.mp3")
    if not os.path.exists(rec_path):
        print(f"Error: {rec_path} not found")
        return
    items = tracks.get(key, [])
    target_count = len(items)
    print(f"\n================ Processing Track {key} ({target_count} items) ================")

    x, db, total_dur = get_audio_envelope(rec_path)
    rule_end = RULE_ENDS.get(key, 0.0)

    # First voiced frame in rule
    v_idx = np.flatnonzero(db > -40)
    rule_start = round(v_idx[0] * 0.01, 2) if len(v_idx) > 0 else 0.05
    rule_bounds = [rule_start, rule_end]

    # Audio after rule
    start_frame = int(rule_end / 0.01)
    # Find first voiced frame after rule
    v_post = np.flatnonzero(db[start_frame:] > -38)
    if len(v_post) == 0:
        print("Error: No voiced frames after rule!")
        return
    item0_start = (start_frame + v_post[0]) * 0.01
    last_frame = start_frame + v_post[-1]
    last_voiced_time = last_frame * 0.01

    # Detect all silence gaps in post-rule audio
    voiced = db > -38
    gaps = []
    i = int(item0_start / 0.01)
    while i <= last_frame:
        if not voiced[i]:
            j = i
            while j <= last_frame and not voiced[j]:
                j += 1
            gap_dur = (j - i) * 0.01
            # Filter tiny micro-pauses < 0.2s
            if gap_dur >= 0.20:
                gaps.append((gap_dur, i, j))
            i = j
        else:
            i += 1

    print(f"  Rule: {rule_bounds[0]:.2f}s -> {rule_bounds[1]:.2f}s | Item 0 starts: {item0_start:.2f}s | Audio ends: {last_voiced_time:.2f}s")
    print(f"  Found {len(gaps)} candidate pause gaps >= 0.2s for {target_count - 1} boundaries needed.")

    if len(gaps) < target_count - 1:
        # Fallback if too few gaps: lower threshold to 0.12s
        gaps = []
        i = int(item0_start / 0.01)
        while i <= last_frame:
            if not voiced[i]:
                j = i
                while j <= last_frame and not voiced[j]:
                    j += 1
                gap_dur = (j - i) * 0.01
                if gap_dur >= 0.12:
                    gaps.append((gap_dur, i, j))
                i = j
            else:
                i += 1
        print(f"  Lowered pause threshold: found {len(gaps)} gaps")

    # Select the (target_count - 1) boundaries
    # We sort gaps by duration and take top (target_count - 1)
    if len(gaps) >= target_count - 1:
        longest = sorted(gaps, key=lambda g: g[0], reverse=True)[: target_count - 1]
        chosen = sorted(longest, key=lambda g: g[1])
    else:
        # If still fewer, interpolate evenly across available gaps
        chosen = sorted(gaps, key=lambda g: g[1])

    # Construct segments
    # Each segment starts at end of previous gap (or item0_start) and ends at start of next gap (or last_frame)
    # Add a small padding (0.05s) without overlapping
    bounds = [int(item0_start / 0.01)] + [x for g in chosen for x in (g[1], g[2])] + [last_frame + 5]
    
    segs = []
    for k in range(0, len(bounds), 2):
        s_sec = round(max(0, bounds[k] * 0.01 - 0.05), 2)
        e_sec = round(min(total_dur, bounds[k + 1] * 0.01 + 0.05), 2)
        segs.append([s_sec, e_sec])

    # Validate count
    if len(segs) > target_count:
        segs = segs[:target_count]
    while len(segs) < target_count:
        last = segs[-1]
        segs.append([last[1], min(total_dur, last[1] + 2.0)])

    print(f"  Formed {len(segs)} segments. First: {segs[0]}, Last: {segs[-1]}")

    # Write timing JSON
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
    print(f"  Saved -> {tpath}")

if __name__ == '__main__':
    keys = sys.argv[1:] if len(sys.argv) > 1 else [f'4-{i}' for i in range(1, 15)]
    for k in keys:
        align_track(k)
