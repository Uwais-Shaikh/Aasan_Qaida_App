import sys, os, subprocess
import numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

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

def find_best_silence(db, t_min, t_max):
    idx_min = int(t_min * 100)
    idx_max = int(t_max * 100)
    best_idx = idx_min + np.argmin(db[idx_min:idx_max])
    return round(best_idx / 100.0, 2), db[best_idx]

ranges = {
    "11-1": (62.5, 65.0),
    "11-2": (63.0, 65.5),
    "11-3": (8.0, 10.0),
    "11-4": (8.8, 10.8),
}

print("=== Exact Rule Cutoffs for Takhti 11 ===")
for tr, (t0, t1) in ranges.items():
    path = f"recordings/SABAQ NO-{tr}.mp3"
    x, db, dur = get_audio_envelope(path)
    t_cut, min_db = find_best_silence(db, t0, t1)
    print(f"Track {tr}: rule_cutoff = {t_cut:.2f}s (db = {min_db:.1f})")
