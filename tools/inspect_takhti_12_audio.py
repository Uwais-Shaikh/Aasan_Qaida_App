"""Inspect Takhti 12 recordings: durations and rule intros.
"""
import os, subprocess, json
import numpy as np

for track in ['12-1', '12-2', '12-3', '12-4']:
    path = f"recordings/SABAQ NO-{track}.mp3"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(x) / 16000.0
    
    # Calculate rms/db in 10ms windows
    hop = 160
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    
    print(f"\n=== Track {track}: total duration {dur:.2f}s ===")
    # Look at silence candidates between 5s and 80s
    silences = []
    in_sil = False
    s_start = 0
    for i, d in enumerate(db):
        t = i * 0.01
        if d < -35.0:
            if not in_sil:
                in_sil = True
                s_start = t
        else:
            if in_sil:
                in_sil = False
                s_dur = t - s_start
                if s_dur >= 0.4 and 3.0 <= s_start <= 90.0:
                    silences.append((s_start, t, s_dur, db[int(s_start*100):int(t*100)].min()))
    print(f"Top silence windows in first 90s:")
    for s_start, s_end, s_dur, min_db in sorted(silences, key=lambda s: s[2], reverse=True)[:10]:
        print(f"  {s_start:.2f}s - {s_end:.2f}s (dur={s_dur:.2f}s, min_db={min_db:.1f})")
