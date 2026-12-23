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

def segment_rawan(path, t_start, n_items, sil_thresh=-32.0, min_sil_dur=0.15):
    x, db, dur = get_audio_envelope(path)
    start_frame = int(t_start * 100)
    db_seg = db[start_frame:]
    is_silent = db_seg < sil_thresh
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
            if g_dur >= min_sil_dur:
                g_mid = t_start + (gap_start + i) / 200.0
                gaps.append((g_dur, g_mid))
    # Pick top n_items - 1 gaps by duration
    top = sorted(gaps, key=lambda g: g[0], reverse=True)[:n_items - 1]
    bounds = sorted([round(g[1], 2) for g in top])
    segs = []
    prev = t_start
    for b in bounds:
        segs.append([prev, b])
        prev = b
    segs.append([prev, round(dur, 2)])
    return x, dur, segs

path = "recordings/SABAQ NO-10-4.mp3"
x, dur, segs = segment_rawan(path, 6.60, 24)
print(f"=== Track 10-4 ({len(segs)} items) ===")
model = WhisperModel("base", device="cpu", compute_type="int8")

with open("content/tracks.json", encoding="utf-8") as f:
    tracks = json.load(f)
expected = [it['t'] for it in tracks['10-4']]

for i, s in enumerate(segs):
    clip = x[int(16000*s[0]):int(16000*s[1])]
    res, _ = model.transcribe(clip, language="ar")
    txt = "".join(r.text for r in res).strip()
    exp = expected[i] if i < len(expected) else "?"
    print(f"  [{i:2d}] {s[0]:5.2f} - {s[1]:5.2f}: exp='{exp}' -> heard='{txt}'")
