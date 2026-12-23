"""Detect silence gaps in 14-1 from 52.0s onwards.
"""
import sys, subprocess, numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
path = "recordings/SABAQ NO-14-1.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-ss', '50.0', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

print(f"Loaded {len(x)/16000.0:.2f}s of audio")

# Compute 100ms frame RMS
frame_size = int(16000 * 0.1) # 100ms
num_frames = len(x) // frame_size
rms_frames = np.zeros(num_frames)
for i in range(num_frames):
    sub = x[i*frame_size : (i+1)*frame_size]
    rms_frames[i] = np.sqrt(np.mean(sub**2))

# Threshold for silence
thresh = 0.015

# Find consecutive silence frames >= 1.0s (10 frames)
silence_runs = []
run_start = None
for i, rms in enumerate(rms_frames):
    t = 50.0 + i * 0.1
    if rms < thresh:
        if run_start is None:
            run_start = t
    else:
        if run_start is not None:
            duration = t - run_start
            if duration >= 1.0:
                silence_runs.append((round(run_start, 2), round(t, 2), round(duration, 2)))
            run_start = None

print(f"Found {len(silence_runs)} silence runs (>= 1.0s):")
for r in silence_runs:
    print(f"  [{r[0]:6.2f}s -> {r[1]:6.2f}s] (dur: {r[2]:4.2f}s)")
