import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel('base', device='cpu', compute_type='int8')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

def get_audio(start, end):
    sf = int(start * 16000)
    ef = int(end * 16000)
    return x[sf:ef]

# We need 28 boundaries between 29 letters in [77.5, 215.5]
# Let's inspect candidate cuts where Whisper finds transition between letters
# Or where gaps between triplets occur.
# Notice each letter has average duration ~4.7s.
# Let's find all gaps >= 0.45s after 77.0s
start_f = int(77.0 / 0.01)
voiced = db > -35
v_idx = np.flatnonzero(voiced)
v_idx = v_idx[v_idx >= start_f]
first_v = v_idx[0]
last_v = v_idx[-1]

gaps = []
i = first_v
while i <= last_v:
    if not voiced[i]:
        j = i
        while j <= last_v and not voiced[j]:
            j += 1
        gaps.append(((j - i) * 0.01, i * 0.01, j * 0.01))
        i = j
    else:
        i += 1

sig = [g for g in gaps if g[0] >= 0.45]
print(f"Total gaps >= 0.45s: {len(sig)}")

# Let's identify the 28 inter-letter cuts among these gaps!
# In each letter (3 speech bursts: Name, Zabar, Sound):
# Gaps 0, 1 are intra-letter. Gap 2 is inter-letter.
# Let's write an algorithm that steps through speech clusters.
