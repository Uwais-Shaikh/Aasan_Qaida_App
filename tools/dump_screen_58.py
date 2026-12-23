import json, sys

sys.stdout.reconfigure(encoding='utf-8')

txt = open('web/data/screens.js', encoding='utf-8').read().strip()
data = json.loads(txt[txt.index('{'):txt.rindex('}')+1])
s = [x for x in data['screens'] if x['screenIndex'] == 58][0]

with open('tools/screen_58_raw.html', 'w', encoding='utf-8') as f:
    f.write(s['sheetHtml'])
print("Wrote tools/screen_58_raw.html")
