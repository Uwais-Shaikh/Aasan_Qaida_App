import json, sys

sys.stdout.reconfigure(encoding='utf-8')

txt = open('web/data/screens.js', encoding='utf-8').read().strip()
data = json.loads(txt[txt.index('{'):txt.rindex('}')+1])

for s in data['screens']:
    if 54 <= s['screenIndex'] <= 58:
        print(f"--- Screen {s['screenIndex']} ---")
        print(f"Title: {s['title']}")
        print(f"Lesson: {s.get('lesson')}")
        print(f"Modes: {s.get('modes')}")
        print(f"Primary Track: {s.get('primaryTrack')}")
        print(f"Total items: {len(s.get('items', []))}")
        for i, it in enumerate(s.get('items', [])):
            if i < 3 or i >= len(s.get('items', [])) - 2:
                print(f"  [{i}] {it['t']} -> {it.get('a')}")
