import json
import subprocess
import numpy as np

with open('content/timings/1-3.json', encoding='utf-8') as f:
    old = json.load(f)

old_segs = old['segments']
print("Old seg count:", len(old_segs))
# Let's inspect old_segs around index 2
print("Old seg 0:", old_segs[0])
print("Old seg 1:", old_segs[1])
print("Old seg 2:", old_segs[2])
print("Old seg 3:", old_segs[3])
print("Old seg 4:", old_segs[4])

# If we remove old_segs[2]:
shifted = old_segs[:2] + old_segs[3:]
print("\nAfter removing glitch seg 2 (count:", len(shifted), "):")
for i, s in enumerate(shifted):
    dur = round(s[1] - s[0], 2)
    print(f"[{i:02d}] {s[0]:.2f} - {s[1]:.2f} ({dur}s)")
