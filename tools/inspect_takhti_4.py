import sys, subprocess, json
import numpy as np
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

print("Loading Whisper model...")
model = WhisperModel('base', device='cpu', compute_type='int8')

def transcribe_file(path):
    print(f"\n--- Transcribing {path} ---")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _ = model.transcribe(audio, beam_size=1)
    count = 0
    first = None
    last = None
    for s in segments:
        count += 1
        if count == 1:
            first = (s.start, s.end, s.text)
        last = (s.start, s.end, s.text)
        print(f"[{s.start:5.2f} - {s.end:5.2f}] {s.text}")
    print(f"Total segments: {count}")
    return count, first, last

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else '4-4'
    transcribe_file(f'recordings/SABAQ NO-{target}.mp3')
