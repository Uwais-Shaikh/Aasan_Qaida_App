"""Inspect Page 70 (Takhti 22: Rasmul Khat) in qaida.txt.
"""
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

with open("content/qaida.txt", "r", encoding="utf-8") as f:
    text = f.read()

for p in text.split("@page"):
    if p.strip().startswith("70"):
        print("@page " + p.strip())
