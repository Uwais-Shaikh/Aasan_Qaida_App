"""Find exact silence valleys for 14-2.
"""
import sys, subprocess, numpy as np

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
path = "recordings/SABAQ NO-14-2.mp3"
raw = subprocess.run([
    'ffmpeg', '-v', 'error', '-i', path,
    '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# Search windows around boundaries
search_windows = [
    (12.5, 14.0), # 0 -> 1
    (16.0, 17.5), # 1 -> 2
    (20.0, 21.5), # 2 -> 3
    (23.5, 25.0), # 3 -> 4
    (26.5, 28.0), # 4 -> 5
    (31.5, 33.0), # 5 -> 6
    (35.5, 37.5), # 6 -> 7
    (39.5, 41.5), # 7 -> 8
    (43.5, 45.5), # 8 -> 9
    (48.0, 50.0), # 9 -> 10
    (52.0, 54.0), # 10 -> 11
    (56.5, 58.5), # 11 -> 12
    (59.5, 61.0), # 12 -> 13
    (63.0, 65.5), # 13 -> 14
    (67.5, 69.5), # 14 -> 15
    (72.5, 74.0), # 15 -> 16
    (76.0, 78.0), # 16 -> 17
    (81.0, 83.0), # 17 -> 18
    (88.5, 90.5), # 18 -> 19
    (92.0, 93.5), # 19 -> 20
    (97.0, 98.5), # 20 end
]

def find_valley(t1, t2):
    win = int(16000 * 0.05)
    best_t = t1
    best_rms = 999.0
    for t in np.arange(t1, t2, 0.02):
        idx = int(t * 16000)
        rms = np.sqrt(np.mean(x[idx:idx+win]**2))
        if rms < best_rms:
            best_rms = rms
            best_t = t
    return best_t, best_rms

valleys = []
for i, (t1, t2) in enumerate(search_windows):
    vt, vrms = find_valley(t1, t2)
    valleys.append(round(vt, 2))
    print(f"Boundary {i:2d} (w{i} -> w{i+1 if i < 20 else 'end'}): {vt:6.2f}s (rms={vrms:7.4f})")

print("\nValleys:", valleys)
