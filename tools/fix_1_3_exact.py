import subprocess
import sys
import json
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

path = 'recordings/SABAQ NO-1-3.mp3'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# 10ms hop
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

# Rule ends at 3.3s. Speech ends at 45.6s.
# We want to find 31 cut points between items.
# Let's inspect the approximate regions for each letter:
# Approximate expected letter times:
#  0: Laam: 3.4 - 4.9
#  1: Baa:  5.1 - 6.6
#  2: Ain:  6.9 - 7.9
#  3: Haa:  8.1 - 9.1
#  4: Jeem: 9.4 - 10.5
#  5: Raa:  11.0 - 11.9
#  6: Saa:  12.2 - 13.4
#  7: Seen: 13.9 - 15.1
#  8: Sheen: 15.4 - 16.6
#  9: Zaal: 16.7 - 17.9
# 10: Kaaf: 18.1 - 19.1
# 11: Noon: 19.3 - 20.6
# 12: Taa:  21.1 - 22.3
# 13: Qaaf: 22.8 - 23.7
# 14: Haa:  23.8 - 25.1
# 15: Faa:  25.6 - 26.5
# 16: Twa:  26.9 - 27.8
# 17: Ghain: 28.2 - 29.5
# 18: Waaw: 29.7 - 30.9
# 19: Suad: 31.2 - 32.3
# 20: Dwaad: 32.4 - 33.3
# 21: Yaa:  33.4 - 34.4
# 22: Zwa:  34.5 - 35.3
# 23: Hamza: 35.5 - 36.6
# 24: Zaa:  36.8 - 37.8
# 25: Ain:  37.9 - 38.8
# 26: Baree Yaa: 38.9 - 40.0
# 27: Daal: 40.2 - 41.4
# 28: Khaa: 41.7 - 42.8
# 29: Jeem: 43.1 - 44.0
# 30: Alif: 44.1 - 44.8
# 31: Meem: 44.9 - 45.7

def find_valley(t_min, t_max):
    f_min = int(t_min * 100)
    f_max = int(t_max * 100)
    min_idx = f_min + np.argmin(db[f_min:f_max])
    return round(min_idx * 0.01, 2)

# Find silence valleys between consecutive items:
valleys = [
    3.35, # start of 0
    find_valley(4.8, 5.2),   # 0 -> 1
    find_valley(6.5, 6.9),   # 1 -> 2
    find_valley(7.8, 8.2),   # 2 -> 3
    find_valley(9.1, 9.5),   # 3 -> 4
    find_valley(10.5, 11.1), # 4 -> 5
    find_valley(11.9, 12.3), # 5 -> 6
    find_valley(13.3, 13.9), # 6 -> 7
    find_valley(15.0, 15.4), # 7 -> 8
    find_valley(16.5, 16.8), # 8 -> 9
    find_valley(17.9, 18.2), # 9 -> 10
    find_valley(19.1, 19.4), # 10 -> 11
    find_valley(20.6, 21.1), # 11 -> 12
    find_valley(22.3, 22.8), # 12 -> 13
    find_valley(23.6, 23.9), # 13 -> 14
    find_valley(25.1, 25.6), # 14 -> 15
    find_valley(26.5, 26.9), # 15 -> 16
    find_valley(27.8, 28.2), # 16 -> 17
    find_valley(29.4, 29.8), # 17 -> 18
    find_valley(30.9, 31.3), # 18 -> 19
    find_valley(32.2, 32.5), # 19 -> 20
    find_valley(33.2, 33.5), # 20 -> 21
    find_valley(34.3, 34.6), # 21 -> 22
    find_valley(35.3, 35.6), # 22 -> 23
    find_valley(36.5, 36.9), # 23 -> 24
    find_valley(37.7, 38.0), # 24 -> 25
    find_valley(38.8, 39.1), # 25 -> 26
    find_valley(40.0, 40.3), # 26 -> 27
    find_valley(41.4, 41.8), # 27 -> 28
    find_valley(42.8, 43.2), # 28 -> 29
    find_valley(44.0, 44.3), # 29 -> 30
    find_valley(44.7, 45.0), # 30 -> 31
    45.75 # end of 31
]

segs = []
for i in range(len(valleys) - 1):
    segs.append([valleys[i], valleys[i+1]])

print("Generated segments count:", len(segs))
for i, s in enumerate(segs):
    dur = round(s[1] - s[0], 2)
    print(f"[{i:02d}] {s[0]:.2f} - {s[1]:.2f} ({dur}s)", flush=True)

# Save to content/timings/1-3.json
out = {
    "key": "1-3",
    "auto": False,
    "rule": [0.38, 3.25],
    "segments": segs,
    "parts": {}
}

with open('content/timings/1-3.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

print("Saved content/timings/1-3.json successfully!", flush=True)
