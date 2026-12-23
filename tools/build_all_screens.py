"""Generate web/data/screens.js containing all 85 TV screens and 26 Home cards,
fully wired with exact audio tracks, item indices, and rule audio.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_content
import build_design

SRC = ROOT / "content" / "qaida.txt"
OUT_JS = ROOT / "web" / "data" / "screens.js"

PALETTE = ["pink", "mint", "sky", "sun", "lav", "leaf"]

def esc(s):
    return html.escape(s, quote=True)

def main():
    pages = build_content.parse(SRC.read_text(encoding="utf-8"))

    # Map items to audio tracks in book order
    tracks = {}
    for p in pages:
        for si, b in enumerate(p["blocks"]):
            if b["type"] != "section":
                continue
            for item_i, item in enumerate(b["items"]):
                item["id"] = f"p{p['page']}s{si}i{item_i}"
                for mode, key in b["tracks"].items():
                    lst = tracks.setdefault(key, [])
                    lst.append({"id": item["id"], "t": item["t"], "page": p["page"]})
                    item.setdefault("a", {})[mode] = [key, len(lst) - 1]

    # Load audio availability
    with open(ROOT / "web" / "data" / "audio.js", "r", encoding="utf-8") as f:
        a_txt = f.read()
    m_audio = re.search(r'window\.QAIDA_AUDIO\s*=\s*(\{.*?\});', a_txt)
    m_rules = re.search(r'window\.QAIDA_RULES\s*=\s*(\{.*?\});', a_txt)
    audio_map = json.loads(m_audio.group(1)) if m_audio else {}
    rules_map = json.loads(m_rules.group(1)) if m_rules else {}

    # Paginate pages into 85 screens
    screens_list = []
    screen_num = 1
    page_to_first_screen = {}
    sabaq_to_first_screen = {}

    for p in pages:
        page_to_first_screen.setdefault(p["page"], screen_num)
        for b in p["blocks"]:
            if b["type"] == "lesson":
                for pill in b["pills"]:
                    m = re.match(r"Sabaq (\d+)", pill)
                    if m:
                        sabaq_to_first_screen.setdefault(int(m.group(1)), screen_num)

        groups = build_design.page_screens(p)
        total_screens_in_page = len(groups)
        lesson_block = next((b for b in p["blocks"] if b["type"] == "lesson"), None)
        lesson_title = " · ".join(lesson_block["pills"]) if lesson_block else f"Kitab page {p['page']}"
        modes_available = sorted(list({m for b in p["blocks"] if b["type"] == "section" for m in b.get("tracks", {})}))

        for gi, g in enumerate(groups):
            sub_title = f" ({gi + 1}/{total_screens_in_page})" if total_screens_in_page > 1 else ""
            full_title = f"{lesson_title}{sub_title}"

            # Collect primary track for this screen
            screen_tracks = []
            for part in g:
                sec = part.get("sec")
                if sec and sec.get("tracks"):
                    for m, tr in sec["tracks"].items():
                        if tr not in screen_tracks:
                            screen_tracks.append(tr)

            primary_track = screen_tracks[0] if screen_tracks else None
            has_rule = bool(primary_track and rules_map.get(primary_track, False))

            # Build Sidebar HTML
            side_parts = []
            chars = 0

            # Determine relevant blocks for this screen
            screen_secs = []
            for part in g:
                sec = part.get("sec")
                if sec and sec not in screen_secs:
                    screen_secs.append(sec)

            has_multiple_titles = len([b for b in p["blocks"] if b["type"] in ("title", "lesson")]) > 1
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
                curr_lesson_title = " · ".join(screen_lesson["pills"])
                full_title = curr_lesson_title
            else:
                curr_lesson_title = lesson_title
                sub_title = f" ({gi + 1}/{total_screens_in_page})" if total_screens_in_page > 1 else ""
                full_title = f"{lesson_title}{sub_title}"

            curr_modes = sorted(list({m for part in g if part.get("sec") for m in part["sec"].get("tracks", {})}))

            for b in [x for x in blocks_to_render if x["type"] in ("title", "note")]:
                if b["type"] == "title":
                    side_parts.append(f'<h3>{esc(b["text"])}</h3>')
                    chars += len(b["text"]) + 40
                elif b["type"] == "note":
                    side_parts.append(f'<div class="nt">{esc(b["text"])}</div>')
                    chars += len(b["text"])

            fs = 28 if chars < 380 else 25 if chars < 560 else 22 if chars < 800 else 19

            rule_html = ""
            if has_rule:
                rule_html = (
                    f'<div class="rule-card has-audio" id="ruleCard">'
                    f'<button class="btn-rule-play" id="btnPlayRule" data-track="{primary_track}" tabindex="0">'
                    f'<span class="icon">&#128266;</span> <span class="txt">Qayda Sunein</span>'
                    f'</button>'
                    f'</div>'
                )

            side_html = (
                f'<div class="side-content" style="font-size:{fs}px">'
                f'{rule_html}'
                f'{"".join(side_parts)}'
                f'</div>'
            )

            # Build Sheet HTML and collect playable items
            body_html_parts = []
            screen_items = []
            ci = screen_num * 3  # color variety

            for part in g:
                if part["type"] == "pills":
                    pills_html = "".join(f'<span>{esc(x)}</span>' for x in part["pills"])
                    body_html_parts.append(f'<div class="pills">{pills_html}</div>')
                    continue

                if part["type"] == "boxes":
                    boxes_out = []
                    for bx in part["boxes"]:
                        cells = []
                        for it in bx["items"]:
                            color = it.get("color") or PALETTE[ci % 6]
                            ci += 1
                            t_esc = esc(it["t"])
                            a_info = it.get("a", {})
                            has_a = bool(a_info)
                            cls = "tile" + ("" if has_a else " mute")
                            attrs = [f'class="{cls}"', f'style="background:var(--{color});color:var(--{color}-t)"', 'tabindex="0"', f'data-t="{t_esc}"']
                            for m_name, ref in a_info.items():
                                attrs.append(f'data-audio-{m_name}="{ref[0]}/{ref[1]}"')
                                attrs.append(f'data-track="{ref[0]}"')
                                attrs.append(f'data-idx="{ref[1]}"')
                            cell_html = f'<div {" ".join(attrs)}><span class="ar" style="font-size:{bx["font"]}px">{t_esc}</span></div>'
                            cells.append(cell_html)
                            if has_a:
                                screen_items.append({"t": it["t"], "a": a_info})

                        boxes_out.append(
                            f'<div class="box">'
                            f'<div class="sec">{esc(bx["sec"]["heading"])}</div>'
                            f'<div class="grid" style="grid-template-columns:repeat({len(bx["items"])},{bx["tw"]}px);height:{bx["row_h"]}px">'
                            f'{"".join(cells)}</div></div>'
                        )
                    body_html_parts.append(f'<div class="boxes">{"".join(boxes_out)}</div>')
                    continue

                if part["type"] in ("groups", "shapes", "questions"):
                    if part.get("head"):
                        body_html_parts.append(f'<div class="sec">{esc(part["sec"]["heading"])}</div>')
                    body_html_parts.append(build_design.special_part_html(part, ci))
                    ci += len(part["items"])
                    continue

                if part.get("head"):
                    h_text = esc(part["sec"]["heading"]) + (" <i>(jaari)</i>" if part.get("cont") else "")
                    body_html_parts.append(f'<div class="sec">{h_text}</div>')

                if part["type"] == "line":
                    it = part["item"]
                    color = it.get("color") or PALETTE[ci % 6]
                    ci += 1
                    t_esc = esc(it["t"])
                    a_info = it.get("a", {})
                    has_a = bool(a_info)
                    cls = "line" + ("" if has_a else " mute")
                    attrs = [f'class="{cls}"', f'style="background:var(--{color});color:var(--{color}-t)"', 'tabindex="0"', f'data-t="{t_esc}"']
                    for m_name, ref in a_info.items():
                        attrs.append(f'data-audio-{m_name}="{ref[0]}/{ref[1]}"')
                        attrs.append(f'data-track="{ref[0]}"')
                        attrs.append(f'data-idx="{ref[1]}"')
                    body_html_parts.append(f'<div {" ".join(attrs)}><span class="ar" style="font-size:{part["font"]}px">{t_esc}</span></div>')
                    if has_a:
                        screen_items.append({"t": it["t"], "a": a_info})
                else: # row
                    cells = []
                    for it in part["items"]:
                        color = it.get("color") or PALETTE[ci % 6]
                        ci += 1
                        t_esc = esc(it["t"])
                        font_size = build_design.item_font(it["t"], part["w"], part["font"])
                        a_info = it.get("a", {})
                        has_a = bool(a_info)
                        cls = "tile" + ("" if has_a else " mute") + (" labeled" if it.get("label") else "")
                        attrs = [f'class="{cls}"', f'style="background:var(--{color});color:var(--{color}-t)"', 'tabindex="0"', f'data-t="{t_esc}"']
                        for m_name, ref in a_info.items():
                            attrs.append(f'data-audio-{m_name}="{ref[0]}/{ref[1]}"')
                            attrs.append(f'data-track="{ref[0]}"')
                            attrs.append(f'data-idx="{ref[1]}"')
                        cells.append(f'<div {" ".join(attrs)}>{build_design.label_html(it)}'
                                     f'<span class="ar" style="font-size:{font_size}px">{t_esc}</span></div>')
                        if has_a:
                            screen_items.append({"t": it["t"], "a": a_info})

                    if len(part["items"]) < part["cols"]:
                        n_items = len(part["items"])
                        cols = part["cols"]
                        col_w = f'calc((100% - {cols - 1} * {build_design.GAP}px) / {cols})'
                        grid_style = f'grid-template-columns:repeat({n_items},{col_w});justify-content:center;min-height:{part["h"] - build_design.GAP}px'
                    else:
                        grid_style = f'grid-template-columns:repeat({part["cols"]},1fr);min-height:{part["h"] - build_design.GAP}px'

                    body_html_parts.append(
                        f'<div class="grid" style="{grid_style}">'
                        f'{"".join(cells)}</div>'
                    )

            sheet_html = "".join(body_html_parts)

            screens_list.append({
                "screenIndex": screen_num,
                "bookPage": p["page"],
                "title": full_title,
                "lesson": curr_lesson_title,
                "modes": curr_modes,
                "primaryTrack": primary_track,
                "hasRule": has_rule,
                "sideHtml": side_html,
                "sheetHtml": sheet_html,
                "itemsCount": len(screen_items),
                "items": screen_items
            })

            screen_num += 1

    # Now build Home Cards
    home_cards = []
    card_idx = 0
    for n, (name, sample) in build_design.SABAQ_NAMES.items():
        color = PALETTE[card_idx % 6]
        target_screen = sabaq_to_first_screen.get(n, 1)
        home_cards.append({
            "type": "sabaq",
            "n": f"Sabaq {n}",
            "t": name,
            "ar": sample,
            "targetScreen": target_screen,
            "bg": f"var(--{color})",
            "text": f"var(--{color}-t)"
        })
        card_idx += 1

    for name, pno in build_design.EXTRA_CARDS:
        color = PALETTE[card_idx % 6]
        target_screen = page_to_first_screen.get(pno, 1)
        home_cards.append({
            "type": "mashq",
            "n": f"page {pno}",
            "t": name,
            "ar": "✎",
            "targetScreen": target_screen,
            "bg": f"var(--{color})",
            "text": f"var(--{color}-t)"
        })
        card_idx += 1

    output_data = {
        "totalScreens": len(screens_list),
        "homeCards": home_cards,
        "screens": screens_list
    }

    OUT_JS.write_text("window.QAIDA_APP_DATA = " + json.dumps(output_data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Generated {len(screens_list)} screens and {len(home_cards)} home cards -> {OUT_JS.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
