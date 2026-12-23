import sys, os, subprocess, json
import numpy as np
from faster_whisper import WhisperModel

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
    idx_min = int(t_min * 100)
    idx_max = int(t_max * 100)
    best_idx = idx_min + np.argmin(db[idx_min:idx_max])
    return round(best_idx / 100.0, 2)

x, db, dur = get_audio_envelope("recordings/SABAQ NO-10-5.mp3")

# Approximate word transitions for 10-5
transitions = [
    (46.0, 48.5),   # 0 to 1
    (56.5, 58.5),   # 1 to 2
    (68.0, 70.0),   # 2 to 3
    (81.5, 84.5),   # 3 to 4
    (112.5, 114.5), # 4 to 5
    (122.0, 124.0), # 5 to 6
    (132.5, 134.5), # 6 to 7
    (143.0, 145.0), # 7 to 8
    (164.5, 166.5), # 8 to 9
]

bounds = [find_best_silence(db, t0, t1) for t0, t1 in transitions]
print(f"10-5 Bounds ({len(bounds)}):", bounds)

segs = []
prev = 36.20
for b in bounds:
    segs.append([prev, b])
    prev = b
segs.append([prev, round(dur, 2)])

model = WhisperModel("base", device="cpu", compute_type="int8")
for i, s in enumerate(segs):
    clip = x[int(16000*s[0]):int(16000*s[1])]
    res, _ = model.transcribe(clip, language="ur")
    txt = "".join(r.text for r in res).strip()
    print(f"  [{i:2d}] {s[0]:5.2f} - {s[1]:5.2f} ({s[1]-s[0]:.2f}s): {txt}")
