"""Find all sections and screens that have NO audio in qaida.txt.
"""
import sys, re

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

with open("content/qaida.txt", "r", encoding="utf-8") as f:
    text = f.read()

pages = text.split("@page")
print(f"Total pages: {len(pages)-1}")

for p_idx, page in enumerate(pages[1:], 1):
    lines = page.strip().split("\n")
    p_num = lines[0].split()[0]
    
    # Check sections in this page
    sec_matches = re.findall(r'@section\s+([^{]+)\{([^}]*)\}', page)
    for title, attrs in sec_matches:
        has_hijje = 'hijje=' in attrs
        has_rawan = 'rawan=' in attrs
        if not has_hijje and not has_rawan:
            # find items under this section
            print(f"Page {p_num:2s}: Section '{title.strip()}' has NO AUDIO! (attrs: {attrs.strip()})")
