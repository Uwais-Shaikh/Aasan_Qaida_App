import sys, os, subprocess
import numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

def get_audio_envelope(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160 # 10ms
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    dur = len(x) / 16000.0
    return x, db, dur

def analyze_rawan(tr, t_start, n_items, sil_thresh=-32.0, min_sil_dur=0.15):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    x, db, dur = get_audio_envelope(path)
    
    start_frame = int(t_start * 100)
    db_seg = db[start_frame:]
    
    # find silent runs
    is_silent = db_seg < sil_thresh
    gaps = []
    in_gap = False
    gap_start = 0
    for i, s in enumerate(is_silent):
        if s and not in_gap:
            in_gap = True
            gap_start = i
        elif not s and in_gap:
            in_gap = False
            g_dur = (i - gap_start) / 100.0
            if g_dur >= min_sil_dur:
                g_mid = t_start + (gap_start + i) / 200.0
                gaps.append((g_dur, g_mid, t_start + gap_start / 100.0, t_start + i / 100.0))
    if in_gap:
        i = len(is_silent)
        g_dur = (i - gap_start) / 100.0
        if g_dur >= min_sil_dur:
            g_mid = t_start + (gap_start + i) / 200.0
            gaps.append((g_dur, g_mid, t_start + gap_start / 100.0, t_start + i / 100.0))
            
    print(f"\n--- Rawaan Track {tr} (needs {n_items-1} boundaries, found {len(gaps)} gaps >= {min_sil_dur}s) ---")
    # sort gaps by duration or position
    # Let's inspect gap durations
    print(f"Top {n_items-1} longest gaps:")
    sorted_by_dur = sorted(gaps, key=lambda g: g[0], reverse=True)
    for g in sorted_by_dur[:n_items+5]:
        print(f"  mid={g[1]:6.2f}s, dur={g[0]:.2f}s ({g[2]:.2f}s - {g[3]:.2f}s)")

analyze_rawan("10-2", 42.60, 16)
analyze_rawan("10-4", 6.60, 24)
analyze_rawan("10-6", 35.15, 10)
analyze_rawan("10-8", 6.90, 10)
analyze_rawan("10-9", 27.40, 11)
