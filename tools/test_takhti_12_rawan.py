"""Test Rawaan segmentation for 12-2 and 12-4.
"""
import sys, subprocess, json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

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
    top = sorted(gaps, key=lambda g: g[0], reverse=True)[:n_items - 1]
    bounds = sorted([round(g[1], 2) for g in top])
    segs = []
    prev = t_start
    for b in bounds:
        segs.append([prev, b])
        prev = b
    # find trailing silence
    end_sil = dur
    for i in range(len(db) - 1, start_frame, -1):
        if db[i] > -30.0:
            end_sil = min(dur, (i + 30) / 100.0)
            break
    segs.append([prev, round(end_sil, 2)])
    return segs

print("=== Testing Track 12-2 (11 items) ===")
segs12_2 = segment_rawan("recordings/SABAQ NO-12-2.mp3", 11.10, 11)
expected12_2 = [
    "مَنْ تَابَ", "مِنْ ثَمَرَةٍ", "مَنْ دَخَلَهٗ", "مِنْ ذِكْرٍ",
    "مَنْ زَكّٰهَا", "مِنْ سَبِيْلٍ", "عَنْ شَيْءٍ", "مَنْ صَبَرَ",
    "مِنْ ضَرِيْعٍ", "مِنْ طِيْنٍ", "مِنْ ظَهِيْرٍ"
]
x, _, _ = get_audio_envelope("recordings/SABAQ NO-12-2.mp3")
for i, s in enumerate(segs12_2):
    clip = x[int(s[0]*16000):int(s[1]*16000)]
    t_list, _ = model.transcribe(clip, language="ar")
    heard = "".join(t.text for t in t_list).strip()
    print(f"Item {i:2d} [{s[0]:5.2f} - {s[1]:5.2f}] exp: {expected12_2[i]} | heard: '{heard}'")

print("\n=== Testing Track 12-4 (14 items) ===")
segs12_4 = segment_rawan("recordings/SABAQ NO-12-4.mp3", 9.25, 14)
expected12_4 = [
    "شَجَرَةً تَخْرُجُ", "ظَلُوْمًا جَهُوْلًا", "بَخْسٍ دَرَاهِمَ", "قَرِيْبًا ذَاقُوْا",
    "صَعِيْدًا زَلَقًا", "قَوْلًا سَدِيْدًا", "غِلَاظٌ شِدَادٌ", "قَوْمًا صَالِحِيْنَ",
    "قُوَّةً ضُعْفًا", "لَيْلًا طَوِيْلًا", "ظِلًّا ظَلِيْلًا", "شِدَادًا فَجَاسُوْا",
    "ثَمَنًا قَلِيْلًا", "خَطَأً كَبِيْرًا"
]
x4, _, _ = get_audio_envelope("recordings/SABAQ NO-12-4.mp3")
for i, s in enumerate(segs12_4):
    clip = x4[int(s[0]*16000):int(s[1]*16000)]
    t_list, _ = model.transcribe(clip, language="ar")
    heard = "".join(t.text for t in t_list).strip()
    print(f"Item {i:2d} [{s[0]:5.2f} - {s[1]:5.2f}] exp: {expected12_4[i]} | heard: '{heard}'")
