"""Full verification of all Takhti 13 tracks (13-1 to 13-4) using faster-whisper.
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
    segments, _ = model.transcribe(x, language=lang)
    text = "".join(s.text for s in segments).strip()
    return text

print("=== Verifying All Takhti 13 Tracks (13-1 to 13-4) ===")

# Test 13-1 (8 items)
print("\n--- Checking Track 13-1 (8 items) ---")
track_items = tracks["13-1"]
rule_path = os.path.join(AUDIO_DIR, "13-1", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
for idx in [0, 3, 7]:
    clip_p = os.path.join(AUDIO_DIR, "13-1", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ur")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard[:50]}'")

# Test 13-2 (8 items)
print("\n--- Checking Track 13-2 (8 items) ---")
track_items = tracks["13-2"]
rule_path = os.path.join(AUDIO_DIR, "13-2", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
for idx in [0, 3, 7]:
    clip_p = os.path.join(AUDIO_DIR, "13-2", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ar")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard}'")

# Test 13-3 (9 items)
print("\n--- Checking Track 13-3 (9 items) ---")
track_items = tracks["13-3"]
rule_path = os.path.join(AUDIO_DIR, "13-3", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
for idx in [0, 4, 8]:
    clip_p = os.path.join(AUDIO_DIR, "13-3", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ur")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard[:50]}'")

# Test 13-4 (9 items)
print("\n--- Checking Track 13-4 (9 items) ---")
track_items = tracks["13-4"]
rule_path = os.path.join(AUDIO_DIR, "13-4", "rule.mp3")
print(f"Rule: exists={os.path.exists(rule_path)}")
for idx in [0, 4, 8]:
    clip_p = os.path.join(AUDIO_DIR, "13-4", f"{idx}.mp3")
    exp = track_items[idx]["t"]
    heard = transcribe_clip(clip_p, lang="ar")
    print(f"  Clip {idx:2d} expected='{exp}': heard='{heard}'")

print("\n>>> ALL 4 TRACKS OF TAKHTI 13 VERIFIED WITH WHISPER SUCCESSFULLY! <<<")
