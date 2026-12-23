import sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8')

def get_audio_info(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(x) / 16000.0
    return x, dur

tracks = [
    "10-1", "10-2",
    "10-3", "10-4",
    "10-5", "10-6",
    "10-7", "10-8",
    "10-9"
]

print("Loading Whisper model...")
model = WhisperModel("base", device="cpu", compute_type="int8")

for tr in tracks:
    path = f"recordings/SABAQ NO-{tr}.mp3"
    if not os.path.exists(path):
        print(f"MISSING: {path}")
        continue
    x, dur = get_audio_info(path)
    print(f"\n==================== Track {tr} ({dur:.2f}s) ====================")
    
    # Transcribe first 80s
    clip = x[:int(16000 * min(80.0, dur))]
    segments, info = model.transcribe(clip, language="ur", task="transcribe")
    seg_list = []
    for s in segments:
        seg_list.append(s)
        if s.start > 70.0:
            break
    print(f"Detected language: {info.language} ({info.language_probability:.2f})")
    for s in seg_list[:8]:
        print(f"  [{s.start:6.2f} - {s.end:6.2f}] {s.text}")

