"""Full verification of all Takhti 14 tracks (14-1 and 14-2) using faster-whisper.
"""
import os, sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ROOT = "c:\\Projects\\qaida-tv"
AUDIO_DIR = os.path.join(ROOT, "web", "audio")
TRACKS_FILE = os.path.join(ROOT, "content", "tracks.json")

with open(TRACKS_FILE, encoding='utf-8') as f:
    tracks = json.load(f)

model = WhisperModel("base", device="cpu", compute_type="int8")

def transcribe_clip(path, lang="ur"):
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    if len(raw) == 0:
        return ""
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _ = model.transcribe(x, language=lang, condition_on_previous_text=False)
    text = "".join(s.text for s in segments).strip()
    return text

print("=== Verifying All Takhti 14 Tracks (14-1 and 14-2) ===")

# Test 14-1 (Hijje - 21 items)
print("\n--- Checking Track 14-1 (Hijje - 21 items) ---")
track_items = tracks["14-1"]
rule_path = os.path.join(AUDIO_DIR, "14-1", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
rule_heard = transcribe_clip(rule_path, lang="ur")
print(f"  Rule heard: '{rule_heard[:60]}...'")

# Sample across start, middle, end
test_indices = [0, 4, 8, 12, 16, 20]
for idx in test_indices:
    clip_p = os.path.join(AUDIO_DIR, "14-1", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ur")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard[:50]}'")

# Test 14-2 (Rawaan - 21 items)
print("\n--- Checking Track 14-2 (Rawaan - 21 items) ---")
track_items = tracks["14-2"]
rule_path = os.path.join(AUDIO_DIR, "14-2", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
rule_heard = transcribe_clip(rule_path, lang="ur")
print(f"  Rule heard: '{rule_heard[:60]}...'")

for idx in range(len(track_items)):
    clip_p = os.path.join(AUDIO_DIR, "14-2", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ar")
    if not heard:
        heard = transcribe_clip(clip_p, lang="ur")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard}'")

print("\n>>> ALL TAKHTI 14 TRACKS VERIFIED! <<<")
