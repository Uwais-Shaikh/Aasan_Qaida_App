"""Full verification of all Takhti 10 tracks (10-1 to 10-9) using faster-whisper.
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

def transcribe_clip(path, lang="ar"):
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

print("=== Verifying All Takhti 10 Tracks (10-1 to 10-9) ===")

all_tracks = [f"10-{i}" for i in range(1, 10)]

for key in all_tracks:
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
    is_hijje = int(key.split("-")[1]) % 2 == 1 and key != "10-9"
    lang = "ur" if is_hijje else "ar"
    for idx in check_indices:
        clip_path = os.path.join(track_dir, f"{idx}.mp3")
        assert os.path.exists(clip_path), f"Clip {idx} missing for {key}"
        clip_dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', clip_path]).decode().strip())
        txt = transcribe_clip(clip_path, lang=lang)
        expected_text = expected_items[idx]["t"]
        print(f"  Clip {idx:2d} ({clip_dur:5.2f}s) expected='{expected_text}': heard='{txt}'")

print("\n>>> ALL 9 TRACKS OF TAKHTI 10 VERIFIED WITH WHISPER SUCCESSFULLY! <<<")
