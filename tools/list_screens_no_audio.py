"""List all screens in web/data/screens.js that have no audio or mute tiles.
"""
import json, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('web/data/screens.js', 'r', encoding='utf-8') as f:
    txt = f.read().strip()
prefix = 'window.QAIDA_APP_DATA = '
txt = txt[len(prefix):].rstrip(';').strip()
data = json.loads(txt)

print(f"Total screens: {len(data['screens'])}")

for s in data['screens']:
    idx = s['screenIndex']
    title = s.get('title', '')
    page = s.get('bookPage')
    primaryTrack = s.get('primaryTrack')
    itemsCount = s.get('itemsCount', 0)
    
    # Count mute vs audio tiles in sheetHtml
    import re
    mute_tiles = len(re.findall(r'class="tile mute"', s.get('sheetHtml', '')))
    audio_tiles = len(re.findall(r'data-audio-', s.get('sheetHtml', '')))
    
    if itemsCount == 0 or mute_tiles > 0 or not primaryTrack:
        print(f"Screen {idx:2d} (p.{page}): items={itemsCount:2d}, audioTiles={audio_tiles:2d}, muteTiles={mute_tiles:2d} | Track: {str(primaryTrack):5s} | {title}")
