"""Analyze all lessons and sections in qaida.txt for audio presence.
"""
import sys, re

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

with open("content/qaida.txt", "r", encoding="utf-8") as f:
    text = f.read()

pages = text.split("@page")

for p_idx, page in enumerate(pages[1:], 1):
    lines = [l.strip() for l in page.strip().split("\n") if l.strip()]
    p_num = lines[0].split()[0]
    
    lesson = None
    title = None
    sections = []
    
    for l in lines:
        if l.startswith("@lesson"):
            lesson = l
        elif l.startswith("@title") and not title:
            title = l
        elif l.startswith("@section"):
            m = re.match(r'@section\s+([^{]+)\{([^}]*)\}', l)
            if m:
                sec_name = m.group(1).strip()
                attrs = m.group(2).strip()
                sections.append((sec_name, attrs))
    
    # Check if this page has any audio
    has_any_audio = any(('hijje=' in a or 'rawan=' in a) for _, a in sections)
    no_audio_secs = [(s, a) for s, a in sections if not ('hijje=' in a or 'rawan=' in a)]
    
    if no_audio_secs:
        print(f"Page {p_num:2s} | {lesson or title}:")
        for s, a in no_audio_secs:
            print(f"    NO AUDIO SECTION: '{s}' (attrs: {a})")
