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

x, db, dur = get_audio_envelope("recordings/SABAQ NO-10-2.mp3")
t_start = 42.60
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
        if g_dur >= 0.15:
            g_mid = t_start + (gap_start + i) / 200.0
            gaps.append((g_dur, g_mid))

# Filter top 15 gaps by duration
top_15 = sorted(gaps, key=lambda g: g[0], reverse=True)[:15]
bounds = sorted([round(g[1], 2) for g in top_15])
print(f"10-2 Bounds ({len(bounds)}):", bounds)

segs = []
prev = t_start
for b in bounds:
    segs.append([prev, b])
    prev = b
segs.append([prev, round(dur, 2)])

model = WhisperModel("base", device="cpu", compute_type="int8")
for i, s in enumerate(segs):
    clip = x[int(16000*s[0]):int(16000*s[1])]
    res, _ = model.transcribe(clip, language="ar")
    txt = "".join(r.text for r in res).strip()
    print(f"  [{i:2d}] {s[0]:5.2f} - {s[1]:5.2f} ({s[1]-s[0]:.2f}s): {txt}")
