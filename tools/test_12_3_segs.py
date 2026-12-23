"""Verify all 14 segments of Track 12-3 with Whisper.
"""
import sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

path = "recordings/SABAQ NO-12-3.mp3"
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

segs = [
    [9.25, 70.50],
    [70.50, 128.25],
    [128.25, 187.30],
    [187.30, 235.63],
    [235.63, 291.41],
    [291.41, 342.20],
    [342.20, 405.48],
    [405.48, 466.55],
    [466.55, 513.22],
    [513.22, 578.53],
    [578.53, 612.04],
    [612.04, 676.39],
    [676.39, 729.57],
    [729.57, 776.00]
]

expected = [
    "شَجَرَةً تَخْرُجُ", "ظَلُوْمًا جَهُوْلًا", "بَخْسٍ دَرَاهِمَ", "قَرِيْبًا ذَاقُوْا",
    "صَعِيْدًا زَلَقًا", "قَوْلًا سَدِيْدًا", "غِلَاظٌ شِدَادٌ", "قَوْمًا صَالِحِيْنَ",
    "قُوَّةً ضُعْفًا", "لَيْلًا طَوِيْلًا", "ظِلًّا ظَلِيْلًا", "شِدَادًا فَجَاسُوْا",
    "ثَمَنًا قَلِيْلًا", "خَطَأً كَبِيْرًا"
]

print("=== Verifying Track 12-3 (14 items) ===")
for i, s in enumerate(segs):
    clip = x[int(s[0]*16000):int(s[1]*16000)]
    t_list, _ = model.transcribe(clip, language="ur")
    heard = "".join(t.text for t in t_list).strip()
    print(f"Item {i:2d} [{s[0]:6.2f} - {s[1]:6.2f}] exp: {expected[i]:16s} | heard: '{heard[:60]}...'")
