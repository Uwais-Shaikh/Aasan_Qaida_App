import subprocess, numpy as np, json
from faster_whisper import WhisperModel
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

model = WhisperModel('base', device='cpu', compute_type='int8')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'recordings/SABAQ NO-3-1.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

letters_29 = [
    'اَ', 'بَ', 'تَ', 'ثَ', 'جَ', 'حَ', 'خَ', 'دَ', 'ذَ', 'رَ',
    'زَ', 'سَ', 'شَ', 'صَ', 'ضَ', 'طَ', 'ظَ', 'عَ', 'غَ', 'فَ',
    'قَ', 'كَ', 'لَ', 'مَ', 'نَ', 'وَ', 'هَ', 'ءَ', 'یَ'
]

# Let's slice the 138s into ~29 chunks and adjust boundaries by listening/transcribing.
# Since total duration from 78.4s to 215.0s is 136.6s, average chunk is 4.71s.
# We can find the silence valleys near multiples of ~4.7s!
# Let's search for silence valleys in the expected time windows.

hop = 160
n = len(x) // hop
frames = x[:n*hop].reshape(n, hop)
rms = np.sqrt((frames**2).mean(axis=1) + 1e-10)
db = 20 * np.log10(rms)

# Transcribe full post-rule audio in 15-second windows to get word timestamps
segments = []
for t_start in range(78, 215, 10):
    t_end = min(215.5, t_start + 12)
    s_idx = int(t_start * 16000)
    e_idx = int(t_end * 16000)
    segs, _ = model.transcribe(x[s_idx:e_idx], beam_size=1, word_timestamps=True, language='ur')
    for s in segs:
        for w in (s.words or []):
            segments.append((round(t_start + w.start, 2), round(t_start + w.end, 2), w.word.strip()))

# Deduplicate words close in time
unique_words = []
for w in sorted(segments, key=lambda a: a[0]):
    if not unique_words or w[0] > unique_words[-1][1] - 0.2:
        unique_words.append(w)

print(f"Detected {len(unique_words)} words across track.")
with open("tools/words_3_1.json", "w", encoding="utf-8") as f:
    json.dump(unique_words, f, ensure_ascii=False, indent=1)
print("Saved tools/words_3_1.json!")
