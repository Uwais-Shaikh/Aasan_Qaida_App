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

def find_best_silence(db, t_min, t_max):
    # find point with minimum dB in [t_min, t_max]
    idx_min = int(t_min * 100)
    idx_max = int(t_max * 100)
    best_idx = idx_min + np.argmin(db[idx_min:idx_max])
    return best_idx / 100.0, db[best_idx]

ranges = {
    "10-1": (44.0, 46.5),
    "10-2": (41.0, 43.5),
    "10-3": (5.5, 7.0),
    "10-4": (5.0, 6.8),
    "10-5": (34.5, 36.5),
    "10-6": (33.5, 35.5),
    "10-7": (5.2, 6.8),
    "10-8": (5.2, 7.0),
    "10-9": (26.0, 27.5),
}

print("=== Exact Rule Cutoffs for Takhti 10 ===")
for tr, (t0, t1) in ranges.items():
    path = f"recordings/SABAQ NO-{tr}.mp3"
    x, db, dur = get_audio_envelope(path)
    t_cut, min_db = find_best_silence(db, t0, t1)
    print(f"Track {tr}: rule_cutoff = {t_cut:.2f}s (db = {min_db:.1f})")
