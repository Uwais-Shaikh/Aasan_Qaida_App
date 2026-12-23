"""Verify 12-1 11 segments with Whisper.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-1.mp3"
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segs = [
    [93.60, 121.03],
    [121.03, 165.62],
    [165.62, 210.59],
    [210.59, 244.27],
    [244.27, 286.00],
    [286.00, 324.18],
    [324.18, 352.66],
    [352.66, 386.69],
    [386.69, 424.63],
    [424.63, 454.26],
    [454.26, 491.68]
]

expected = [
    "مَنْ تَابَ", "مِنْ ثَمَرَةٍ", "مَنْ دَخَلَهٗ", "مِنْ ذِكْرٍ",
    "مَنْ زَكّٰهَا", "مِنْ سَبِيْلٍ", "عَنْ شَيْءٍ", "مَنْ صَبَرَ",
    "مِنْ ضَرِيْعٍ", "مِنْ طِيْنٍ", "مِنْ ظَهِيْرٍ"
]

print("=== Verifying Track 12-1 (11 items) ===")
for i, s in enumerate(segs):
    clip = x[int(s[0]*16000):int(s[1]*16000)]
    t_list, _ = model.transcribe(clip, language="ur")
    heard = "".join(t.text for t in t_list).strip()
    print(f"Item {i:2d} [{s[0]:6.2f} - {s[1]:6.2f}] exp: {expected[i]:12s} | heard: '{heard}'")
