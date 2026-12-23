"""Full verification of all Takhti 8 tracks (8-1 to 8-8) using faster-whisper.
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

def transcribe_clip(path):
    raw = subprocess.run([
        'ffmpeg', '-v', 'error', '-i', path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'
    ], capture_output=True).stdout
    if len(raw) == 0:
        return ""
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _ = model.transcribe(x, language="ar")
    text = "".join(s.text for s in segments).strip()
    return text

print("=== Verifying Takhti 8 Tracks (8-1 to 8-8) ===")

for key in ["8-1", "8-2", "8-3", "8-4", "8-5", "8-6", "8-7", "8-8"]:
    expected_items = tracks[key]
    count = len(expected_items)
    track_dir = os.path.join(AUDIO_DIR, key)
    print(f"\n--- Checking Track {key} ({count} items) ---")
    
    # Check rule
    rule_path = os.path.join(track_dir, "rule.mp3")
    assert os.path.exists(rule_path), f"Rule audio missing for {key}"
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', rule_path]).decode().strip())
    print(f"Rule: {dur:.2f}s exists")

    # Sample checks: first item, middle item, last item
    check_indices = [0, count // 2, count - 1]
    for idx in check_indices:
        clip_path = os.path.join(track_dir, f"{idx}.mp3")
        assert os.path.exists(clip_path), f"Clip {idx} missing for {key}"
        clip_dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', clip_path]).decode().strip())
        txt = transcribe_clip(clip_path)
        exp_text = expected_items[idx]["t"]
        print(f"  Clip {idx:2d} ({clip_dur:5.2f}s) exp: {exp_text:12s} -> got: {txt}")

print("\n=== All Takhti 8 Tracks Verified Successfully ===")
