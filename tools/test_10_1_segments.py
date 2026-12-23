import sys, os, subprocess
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

x, db, dur = get_audio_envelope("recordings/SABAQ NO-10-1.mp3")
t_start = 45.30
start_frame = int(t_start * 100)
db_seg = db[start_frame:]
is_silent = db_seg < -32.0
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
        if g_dur >= 0.8:
            g_mid = t_start + (gap_start + i) / 200.0
            gaps.append(round(g_mid, 2))

# sort chronologically
bounds = sorted(gaps)
print(f"10-1 Bounds ({len(bounds)}):", bounds)

# Construct segments
segs = []
prev = t_start
for b in bounds:
    segs.append([prev, b])
    prev = b
segs.append([prev, round(dur, 2)])

print(f"Total segments: {len(segs)}")
for i, s in enumerate(segs):
    print(f"  [{i:2d}] {s[0]:6.2f} - {s[1]:6.2f} (dur={s[1]-s[0]:.2f}s)")
