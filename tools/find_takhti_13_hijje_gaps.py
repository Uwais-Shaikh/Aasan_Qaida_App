"""Find and test all word boundaries in Hijje tracks 13-1 (8 items) and 13-3 (9 items).
"""
import subprocess, numpy as np

def find_gaps(path, t_start, sil_thresh=-32.0, min_dur=1.2):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    dur = len(x) / 16000.0

    start_frame = int(t_start * 100)
    in_sil = False
    s_start = 0
    gaps = []
    for i in range(start_frame, len(db)):
        t = i * 0.01
        if db[i] < sil_thresh:
            if not in_sil:
                in_sil = True
                s_start = t
        else:
            if in_sil:
                in_sil = False
                if t - s_start >= min_dur:
                    gaps.append((s_start, t, t - s_start, (s_start + t) / 2))
    return dur, gaps

print("=== Gaps in 13-1 (need 7 boundaries for 8 items, t_start=65.4) ===")
dur1, gaps1 = find_gaps("recordings/SABAQ NO-13-1.mp3", 65.4, min_dur=1.4)
print(f"Total: {dur1:.2f}s, found {len(gaps1)} gaps >= 1.4s:")
for s_start, s_end, d, mid in gaps1:
    print(f"  {s_start:6.2f}s -> {s_end:6.2f}s (dur={d:5.2f}s, mid={mid:6.2f}s)")

print("\n=== Gaps in 13-3 (need 8 boundaries for 9 items, t_start=76.4) ===")
dur3, gaps3 = find_gaps("recordings/SABAQ NO-13-3.mp3", 76.4, min_dur=1.4)
print(f"Total: {dur3:.2f}s, found {len(gaps3)} gaps >= 1.4s:")
for s_start, s_end, d, mid in gaps3:
    print(f"  {s_start:6.2f}s -> {s_end:6.2f}s (dur={d:5.2f}s, mid={mid:6.2f}s)")
