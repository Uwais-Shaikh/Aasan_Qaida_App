import os, sys, json, subprocess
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

for tr in ["10-1", "10-2"]:
    path = f"recordings/SABAQ NO-{tr}.mp3"
    x, db, dur = get_audio_envelope(path)
    print(f"Track {tr}: duration={dur:.2f}s")
    # find silences > 0.3s between 35s and 65s
    for t in np.arange(35.0, min(70.0, dur), 0.5):
        idx = int(t * 100)
        mean_db = db[idx:idx+50].mean()
        if mean_db < -35:
            print(f"  Silence around {t:.2f}s: db={mean_db:.1f}")
