import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')

txt = open('web/data/screens.js', encoding='utf-8').read().strip()
data = json.loads(txt[txt.index('{'):txt.rindex('}')+1])
s = [x for x in data['screens'] if x['screenIndex'] == 58][0]

grids = re.findall(r'<div class="grid"[^>]*style="([^"]*)"[^>]*>(.*?)</div>', s['sheetHtml'])
print(f"Total grids on Screen 58: {len(grids)}")
for i, (style, content) in enumerate(grids):
    tiles = re.findall(r'data-t="([^"]*)"', content)
    print(f"Grid {i}: style='{style}'")
    print(f"   tiles ({len(tiles)}): {tiles}")
