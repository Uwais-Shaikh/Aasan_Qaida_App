"""Survey all recordings, tracks, screens, and check what is missing.
"""
import os, sys, json, re

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

# List all recordings
rec_files = sorted(os.listdir("recordings"))
print("=== All recordings in recordings/ ===")
for r in rec_files:
    if r.endswith(".mp3"):
        sz = os.path.getsize(os.path.join("recordings", r))
        print(f"  {r:25s} ({sz:>10,d} bytes)")

# Parse qaida.txt to see all sections, lessons, and pages
with open("content/qaida.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("\n=== All @lesson / @section in content/qaida.txt ===")
curr_page = 0
for idx, line in enumerate(lines):
    line = line.strip()
    if line.startswith("@page"):
        curr_page = line.split()[1]
    elif line.startswith("@lesson") or line.startswith("@title") or line.startswith("@section"):
        print(f"p.{curr_page:<3} L{idx+1:<4}: {line}")
