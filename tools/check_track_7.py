"""Check Takhti 7 items.
"""
import json, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('content/tracks.json', 'r', encoding='utf-8') as f:
    tracks = json.load(f)

for k, items in tracks.items():
    if k.startswith('7-'):
        print(f"\nTrack {k} ({len(items)} items):")
        print("  " + " | ".join(it['t'] for it in items[:15]))
