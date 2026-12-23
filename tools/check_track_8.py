"""Check items of Takhti 8 in tracks.json.
"""
import json, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('content/tracks.json', 'r', encoding='utf-8') as f:
    tracks = json.load(f)

for k, items in tracks.items():
    if k.startswith('8-'):
        print(f"\nTrack {k} ({len(items)} items):")
        print("  " + " | ".join(it['t'] for it in items[:15]))
