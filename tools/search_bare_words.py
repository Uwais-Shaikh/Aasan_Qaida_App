"""Search with stripped tashkeel.
"""
import json, sys, re

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('content/tracks.json', 'r', encoding='utf-8') as f:
    tracks = json.load(f)

def strip_tashkeel(s):
    return re.sub(r'[\u064B-\u065F\u0670\u06D6-\u06ED]', '', s)

targets = ["عادا", "كنت", "عام", "فمن", "مرض", "عند", "غشاوة", "منه", "تبوا", "لشايء", "لكنا", "افاين"]

matches = {t: [] for t in targets}

for trk, items in tracks.items():
    for idx, it in enumerate(items):
        bare = strip_tashkeel(it['t']).strip()
        for t in targets:
            if bare == t:
                matches[t].append((trk, idx, it['t']))

for t, lst in matches.items():
    print(f"\nTarget: {t}")
    for m in lst[:5]:
        print(f"  {m[0]}[{m[1]}]: '{m[2]}'")
