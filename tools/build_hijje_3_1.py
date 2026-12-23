import subprocess, numpy as np, json
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

# Start after rule
start_time = 78.40
end_time = 215.20

# We need 28 boundaries
# Let's search sequentially: starting from start_time,
# each letter is at least 3.4s and at most 5.8s.
# Inside [cur + 3.4, cur + 5.8], we find the best silence gap!

def find_best_boundary(cur_start, min_dur=3.5, max_dur=5.8):
    search_s = cur_start + min_dur
    search_e = min(end_time - 1.0, cur_start + max_dur)
    sf = int(search_s / 0.01)
    ef = int(search_e / 0.01)
    
    # Smooth db
    sub_db = db[sf:ef]
    min_idx = np.argmin(sub_db)
    valley_time = search_s + min_idx * 0.01
    
    # Find the silence bounds around valley_time (< -35 dB)
    vf = sf + min_idx
    left = vf
    while left > sf and db[left] < -34:
        left -= 1
    right = vf
    while right < ef and db[right] < -34:
        right += 1
        
    return left * 0.01, right * 0.01

boundaries = []
cur = start_time
for i in range(28):
    gap_s, gap_e = find_best_boundary(cur)
    # The cut is in the middle of the silence gap
    cut = round((gap_s + gap_e) / 2.0, 2)
    boundaries.append(cut)
    cur = cut

print(f"Generated 28 boundaries for 29 letters:")
cuts = [start_time] + boundaries + [end_time]
segs = []
for i in range(29):
    s = cuts[i]
    e = cuts[i+1]
    segs.append([round(s, 2), round(e, 2)])
    print(f"[{i:02d}] {s:.2f}s - {e:.2f}s (dur: {e-s:.2f}s)")

t31 = {
    "key": "3-1",
    "auto": False,
    "rule": [0.0, 76.80],
    "segments": segs,
    "parts": {}
}
with open("content/timings/3-1.json", "w", encoding="utf-8") as f:
    json.dump(t31, f, ensure_ascii=False, indent=1)

print("Saved content/timings/3-1.json!")
