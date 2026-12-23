"""Inspect Imtihaan sections across pages.
"""
import sys, re

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

with open("content/qaida.txt", "r", encoding="utf-8") as f:
    text = f.read()

pages = text.split("@page")
for p in pages[1:]:
    lines = [l.strip() for l in p.strip().split("\n") if l.strip()]
    p_num = lines[0].split()[0]
    for idx, l in enumerate(lines):
        if "@section Imtihaan" in l:
            # print next few lines
            items = []
            for j in range(idx+1, len(lines)):
                if lines[j].startswith("@"):
                    break
                items.append(lines[j])
            print(f"Page {p_num}: Imtihaan items: {' / '.join(items)}")
