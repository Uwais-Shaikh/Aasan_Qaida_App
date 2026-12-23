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

def analyze_gaps(tr, t_start, sil_thresh=-32.0, min_dur=0.5):
    path = f"recordings/SABAQ NO-{tr}.mp3"
    x, db, dur = get_audio_envelope(path)
    start_frame = int(t_start * 100)
    db_seg = db[start_frame:]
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
            if g_dur >= min_dur:
                g_mid = t_start + (gap_start + i) / 200.0
                gaps.append((g_dur, g_mid, t_start + gap_start / 100.0, t_start + i / 100.0))
    print(f"Track {tr}: found {len(gaps)} gaps >= {min_dur}s")
    for g in sorted(gaps, key=lambda x: x[0], reverse=True)[:25]:
        print(f"  mid={g[1]:6.2f}s, dur={g[0]:.2f}s ({g[2]:.2f}s - {g[3]:.2f}s)")

print("=== 10-1 gaps >= 0.8s ===")
analyze_gaps("10-1", 45.30, min_dur=0.8)

print("=== 10-5 gaps >= 1.0s ===")
analyze_gaps("10-5", 36.20, min_dur=1.0)

print("=== 10-7 gaps >= 1.0s ===")
analyze_gaps("10-7", 6.75, min_dur=1.0)
