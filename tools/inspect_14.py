import json, sys

sys.stdout.reconfigure(encoding='utf-8')
for t in ['14-1', '14-2']:
    try:
        with open(f'content/timings/{t}.json', 'r', encoding='utf-8') as f:
            d = json.load(f)
            print(t, 'rule:', d.get('rule'), 'words:', len(d.get('words', [])))
            for i, w in enumerate(d.get('words', [])):
                print(f"  {i}: {w.get('text')} [{w.get('start')}-{w.get('end')}]")
    except Exception as e:
        print(t, e)
