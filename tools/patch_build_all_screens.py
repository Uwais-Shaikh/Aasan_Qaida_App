with open('tools/build_all_screens.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = """            # Build Sidebar HTML
            side_parts = []
            chars = 0
            for b in p["blocks"]:
                if b["type"] == "title":
                    side_parts.append(f'<h3>{esc(b["text"])}</h3>')
                    chars += len(b["text"]) + 40
                elif b["type"] == "note":
                    side_parts.append(f'<div class="nt">{esc(b["text"])}</div>')
                    chars += len(b["text"])"""

repl = """            # Build Sidebar HTML
            side_parts = []
            chars = 0

            # Determine relevant blocks for this screen
            screen_secs = []
            for part in g:
                sec = part.get("sec")
                if sec and sec not in screen_secs:
                    screen_secs.append(sec)

            has_multiple_titles = len([b for b in p["blocks"] if b["type"] == "title"]) > 1
            if total_screens_in_page > 1 and has_multiple_titles:
                current_prefix = []
                sec_to_prefix = {}
                for b in p["blocks"]:
                    if b["type"] in ("title", "note"):
                        current_prefix.append(b)
                    elif b["type"] == "section":
                        sec_to_prefix[id(b)] = list(current_prefix)
                        current_prefix = []

                screen_blocks = []
                for s in screen_secs:
                    for b in sec_to_prefix.get(id(s), []):
                        if b not in screen_blocks:
                            screen_blocks.append(b)

                blocks_to_render = screen_blocks if screen_blocks else [b for b in p["blocks"] if b["type"] in ("title", "note")]
            else:
                blocks_to_render = [b for b in p["blocks"] if b["type"] in ("title", "note")]

            for b in blocks_to_render:
                if b["type"] == "title":
                    side_parts.append(f'<h3>{esc(b["text"])}</h3>')
                    chars += len(b["text"]) + 40
                elif b["type"] == "note":
                    side_parts.append(f'<div class="nt">{esc(b["text"])}</div>')
                    chars += len(b["text"])"""

assert target in text, "target not found in build_all_screens.py"

text = text.replace(target, repl)
with open('tools/build_all_screens.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Successfully patched build_all_screens.py!")
