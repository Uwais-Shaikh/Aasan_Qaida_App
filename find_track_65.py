import json

# Check marker_data.js for duration around 65.15
with open('tools/marker_data.js', 'r', encoding='utf-8') as f:
    text = f.read()

s = text.replace('window.MARKER = ', '').strip().rstrip(';')
data = json.loads(s)
for k, v in data.items():
    dur = v.get('duration', 0)
    if abs(dur - 65.15) < 0.5:
        print(f"Track {k} has duration {dur}")
