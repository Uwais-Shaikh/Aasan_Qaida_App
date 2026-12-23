"""Check all words with 'منه' or 'عاد' or 'فمن' in tracks.
"""
import json, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('content/tracks.json', 'r', encoding='utf-8') as f:
    tracks = json.load(f)

for trk, items in tracks.items():
    for idx, it in enumerate(items):
        t = it['t']
        if 'من' in t or 'عاد' in t or 'عام' in t or 'فمن' in t or 'غشاو' in t:
            print(f"  {trk}[{idx}]: '{t}'")
