import os
import sys
import json
import subprocess
import numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ROOT = "c:\\Projects\\qaida-tv"
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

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

def segment_track(key, start_sec, count, threshold_db=-38, min_gap=0.15, extra_cuts=None):
    rec_path = os.path.join(ROOT, "recordings", f"SABAQ NO-{key}.mp3")
    x, db, total_dur = get_audio_envelope(rec_path)
    
    start_frame = int(start_sec / 0.01)
    voiced = db > threshold_db
    v_idx = np.flatnonzero(voiced)
    v_idx = v_idx[v_idx >= start_frame]
    first_v = v_idx[0]
    last_v = v_idx[-1]

    gaps = []
    i = first_v
    while i <= last_v:
        if not voiced[i]:
            j = i
            while j <= last_v and not voiced[j]:
                j += 1
            gap_dur = (j - i) * 0.01
            gaps.append((gap_dur, i, j))
            i = j
        else:
            i += 1

    # Filter out tiny micro-gaps
    valid_gaps = [g for g in gaps if g[0] >= min_gap]
    
    # If we need count items, we need count - 1 cuts
    num_cuts = count - 1
    if extra_cuts:
        num_cuts -= len(extra_cuts)
        
    longest = sorted(valid_gaps, key=lambda g: g[0], reverse=True)[:num_cuts]
    
    # Combine with extra cuts if specified
    all_cuts = list(longest)
    if extra_cuts:
        for ec in extra_cuts:
            # find closest gap or create synthetic cut
            frame = int(ec / 0.01)
            all_cuts.append((0.2, frame, frame + 10))
            
    cut = sorted(all_cuts, key=lambda g: g[1])
    bounds = [first_v] + [x for g in cut for x in (g[1], g[2])] + [last_v + 1]
    segs = [[round(bounds[k]*0.01, 2), round(bounds[k+1]*0.01, 2)] for k in range(0, len(bounds), 2)]
    return segs

print("1. Generating 2-1 timings (55 items)...")
segs_21 = segment_track("2-1", start_sec=6.6, count=55, threshold_db=-38)
assert len(segs_21) == 55, f"Expected 55 segs in 2-1, got {len(segs_21)}"
t21 = {
    "key": "2-1",
    "auto": False,
    "rule": [0.0, 6.30],
    "segments": segs_21,
    "parts": {}
}
with open(os.path.join(TIMINGS_DIR, "2-1.json"), "w", encoding="utf-8") as f:
    json.dump(t21, f, ensure_ascii=False, indent=1)
print(f"2-1 saved: rule [0.0, 6.30], {len(segs_21)} segments.")

print("2. Generating 2-2 timings (55 items)...")
segs_22 = segment_track("2-2", start_sec=6.65, count=55, threshold_db=-38)
assert len(segs_22) == 55, f"Expected 55 segs in 2-2, got {len(segs_22)}"
t22 = {
    "key": "2-2",
    "auto": False,
    "rule": [0.0, 6.45],
    "segments": segs_22,
    "parts": {}
}
with open(os.path.join(TIMINGS_DIR, "2-2.json"), "w", encoding="utf-8") as f:
    json.dump(t22, f, ensure_ascii=False, indent=1)
print(f"2-2 saved: rule [0.0, 6.45], {len(segs_22)} segments.")

print("3. Generating 2-3 timings (43 items)...")
# For 2-3, we know Item 0 (تف) ends at ~9.75s and Item 1 (وهن) starts at ~9.85s.
# We include 9.8s as an extra cut point so تف and وهن are never merged.
segs_23 = segment_track("2-3", start_sec=6.5, count=43, threshold_db=-38, min_gap=0.15, extra_cuts=[9.80])
assert len(segs_23) == 43, f"Expected 43 segs in 2-3, got {len(segs_23)}"
t23 = {
    "key": "2-3",
    "auto": False,
    "rule": [0.21, 5.94],
    "segments": segs_23,
    "parts": {}
}
with open(os.path.join(TIMINGS_DIR, "2-3.json"), "w", encoding="utf-8") as f:
    json.dump(t23, f, ensure_ascii=False, indent=1)
print(f"2-3 saved: rule [0.21, 5.94], {len(segs_23)} segments.")

print("ALL TAKHTI 2 TIMINGS GENERATED SUCCESSFULLY!")
