with open('tools/build_all_screens.py', 'r', encoding='utf-8') as f:
    c = f.read()

target = """            has_multiple_titles = len([b for b in p["blocks"] if b["type"] == "title"]) > 1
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

            for b in blocks_to_render:"""

replacement = """            has_multiple_titles = len([b for b in p["blocks"] if b["type"] in ("title", "lesson")]) > 1
            if total_screens_in_page > 1 and has_multiple_titles:
                current_prefix = []
                sec_to_prefix = {}
                for b in p["blocks"]:
                    if b["type"] in ("title", "note", "lesson"):
                        current_prefix.append(b)
                    elif b["type"] == "section":
                        sec_to_prefix[id(b)] = list(current_prefix)
                        current_prefix = []

                screen_blocks = []
                for s in screen_secs:
                    for b in sec_to_prefix.get(id(s), []):
                        if b not in screen_blocks:
                            screen_blocks.append(b)

                blocks_to_render = screen_blocks if screen_blocks else [b for b in p["blocks"] if b["type"] in ("title", "note", "lesson")]
            else:
                blocks_to_render = [b for b in p["blocks"] if b["type"] in ("title", "note", "lesson")]

            screen_lesson = next((b for b in blocks_to_render if b["type"] == "lesson"), None)
            if screen_lesson and total_screens_in_page > 1 and len([b for b in p["blocks"] if b["type"] == "lesson"]) > 1:
                full_title = " · ".join(screen_lesson["pills"])
            else:
                sub_title = f" ({gi + 1}/{total_screens_in_page})" if total_screens_in_page > 1 else ""
                full_title = f"{lesson_title}{sub_title}"

            for b in [x for x in blocks_to_render if x["type"] in ("title", "note")]:"""

c_norm = c.replace('\r\n', '\n')
target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')
assert target_norm in c_norm, 'Target string not found in build_all_screens.py'
new_c = c_norm.replace(target_norm, replacement_norm)
with open('tools/build_all_screens.py', 'w', encoding='utf-8', newline='') as f:
    f.write(new_c)
print('Successfully patched build_all_screens.py!')
