with open('tools/build_design.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = """def page_screens(page):
    \"\"\"Split a page into screens; every screen gets the largest scale at which its own sections fit.\"\"\"
    parts = fit_parts(page)
    if sum(p["h"] + (52 if p.get("head") else 0) for p in parts) <= SHEET_H:
        return [parts]"""

repl1 = """def page_screens(page):
    \"\"\"Split a page into screens; every screen gets the largest scale at which its own sections fit.\"\"\"
    has_break = any(b.get("break") for b in page.get("blocks", []) if b.get("type") == "section")
    parts = fit_parts(page)
    if not has_break and sum(p["h"] + (52 if p.get("head") else 0) for p in parts) <= SHEET_H:
        return [parts]"""

target2 = """def paginate(parts):
    screens, cur, used = [], [], 0
    for i, p in enumerate(parts):
        h = p["h"] + (52 if p.get("head") else 0)
        if p.get("head") and cur:"""

repl2 = """def paginate(parts):
    screens, cur, used = [], [], 0
    for i, p in enumerate(parts):
        h = p["h"] + (52 if p.get("head") else 0)
        is_break = bool(p.get("break") or (p.get("sec") and p["sec"].get("break") and p.get("head")))
        if is_break and cur:
            screens.append(cur)
            cur, used = [], 0
        elif p.get("head") and cur:"""

assert target1 in text, "target1 not found"
assert target2 in text, "target2 not found"

text = text.replace(target1, repl1).replace(target2, repl2)
with open('tools/build_design.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Successfully patched build_design.py!")
