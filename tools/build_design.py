"""Render every takhti (book page) of content/qaida.txt as a 1920x1080 TV screen in the
approved design style -> design/takhtiyan.html.

  py tools/build_design.py            build design/takhtiyan.html
  takhtiyan.html?s=<n>                shows only screen n at full 1920x1080 (used for PNG export)
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_content  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design" / "takhtiyan.html"

SHEET_W = 1920 - 440 - 80      # sheet inner width
SHEET_H = 1080 - 120 - 84 - 56  # sheet inner height (bar, footer, padding)
GAP = 16
PALETTE = ["pink", "mint", "sky", "sun", "lav", "leaf"]
MARKS = re.compile(r"[ً-ٰٟۖ-ۭـ]")

SABAQ_NAMES = {
    1: ("Mufradaat", "ا ب"), 2: ("Murakkabaat", "لا"), 3: ("Harakaat", "بَ بِ"), 4: ("Huroof-e-Maddah", "بَا"),
    5: ("Harakaat-e-Maddah", "بٰ"), 6: ("Huroof-e-Leen", "بَوْ"), 7: ("Tanween", "بً"), 8: ("Sukoon (Jazm)", "اَبْ"),
    9: ("Qalqala", "قْ"), 10: ("Tashdeed", "بّ"), 11: ("Izhaar", "مِنْ"), 12: ("Ikhfa", "مِنْ تَ"),
    13: ("Idghaam", "مِنْ يَّ"), 14: ("Iqlaab", "مِنْۢ بَ"), 15: ("Meem Saakin", "هُمْ"), 16: ("Huroof-e-Qamari", "اَلْقَ"),
    17: ("Huroof-e-Shamsi", "اَلشَّ"), 18: ("Raa ke Qaide", "رَ"), 19: ("Madd ke Qaide", "جَآءَ"),
    20: ("Lafz-e-Allah", "اللّٰهُ"), 21: ("Aayat ke Qaide", "۝"), 22: ("Rasmul Khat", "قَالُوْا"),
}


# Home cards after the 22 sabaq cards: (name, book page)
EXTRA_CARDS = [("Mashq 1–2", 8), ("Umoomi Mashq 4", 35), ("Mashq 7", 71), ("Mashq 8", 74), ("Aakhri Imtihaan", 75)]


def esc(s):
    return html.escape(s, quote=True)


def letters(t):
    """Approximate rendered width of an Arabic string in 'letter widths' (joined letters are narrower)."""
    n = len(MARKS.sub("", t).replace(" ", ""))
    width = n if n <= 4 else 4 + (n - 4) * 0.72
    return width + 0.5 * t.count(" ")


# ---------- layout ----------

K = 0.52  # rendered width of one letter, in em


def item_font(t, w, font):
    """Shrink a single tile's font only if its own text is too wide for the tile."""
    return int(min(font, (w - 44) / (K * letters(t) + 0.5)))


def grid_layout(sec, scale):
    items = sec["items"]
    n = len(items)
    lens = sorted(letters(i["t"]) for i in items) or [1]
    typical = lens[int(0.8 * (len(lens) - 1))]  # size columns for most items, not the single longest
    base = (112 if sec["size"] == "xl" else 84) * scale
    need = base * (K * typical + 0.5) + 44
    cols = int((SHEET_W + GAP) // (need + GAP))
    cols = max(1, min(n, 10, cols))
    if sec["cols"] and n <= sec["cols"] and (SHEET_W - GAP * (n - 1)) / n >= need:
        cols = n
    elif sec["cols"] and n <= 2 * sec["cols"] and cols > sec["cols"]:
        cols = sec["cols"]  # small sections keep the book's columns (e.g. hamza words under the 4 forms)
    w = (SHEET_W - GAP * (cols - 1)) / cols
    font = int(min(base, (w - 44) / (K * typical + 0.5)))
    row_h = int(max(font * 1.3 + 12, 80))
    return cols, font, row_h, w


def lines_layout(sec, scale):
    longest = max((letters(i["t"]) for i in sec["items"]), default=1)
    font = int(min(80 * scale, (SHEET_W - 100) / (K * longest + 1)))
    return font, int(font * 1.45 + 16)


def sheet_parts(page, scale=1.0):
    """Flatten a page into sheet elements with estimated heights."""
    parts = []
    first_lesson_seen = False
    for b in page["blocks"]:
        if b["type"] == "lesson":
            if first_lesson_seen:
                parts.append({"type": "pills", "pills": b["pills"], "h": 70})
            first_lesson_seen = True
        elif b["type"] == "section":
            if b["kind"] == "shapes":
                cols = 5 if len(b["items"]) > 8 else min(4, len(b["items"]))
                card_h = 180
                rows = [b["items"][i:i + cols] for i in range(0, len(b["items"]), cols)]
                for k, r in enumerate(rows):
                    parts.append({"type": "shapes", "sec": b, "items": r, "cols": cols, "card_h": card_h,
                                  "h": card_h + 10, "head": k == 0})
                continue
            if b["kind"] == "questions":
                half = (len(b["items"]) + 1) // 2
                parts.append({"type": "questions", "sec": b, "items": b["items"], "h": half * 74, "head": True})
                continue
            if b["kind"] == "groups":
                cell = 92
                lines, cur, used = [], [], 0
                for it in b["items"]:
                    if it["t"] == "/":
                        lines.append(cur)
                        cur, used = [], 0
                        continue
                    w = cell * len(it["letters"]) + 8
                    if cur and used + 28 + w > SHEET_W:
                        lines.append(cur)
                        cur, used = [], 0
                    cur.append(it)
                    used += (28 if used else 0) + w
                lines.append(cur)
                lines = [ln for ln in lines if ln]
                for k, ln in enumerate(lines):
                    parts.append({"type": "groups", "sec": b, "items": ln, "cell": cell, "h": cell + 18,
                                  "head": k == 0})
                continue
            if b["kind"] == "lines":
                font, row_h = lines_layout(b, scale)
                for k, it in enumerate(b["items"]):
                    parts.append({"type": "line", "sec": b, "item": it, "font": font, "h": row_h + 12,
                                  "head": k == 0})
            else:
                cols, font, row_h, w = grid_layout(b, scale)
                if b["kind"] == "labeled":
                    row_h += 44  # room for the Roman label above the Arabic
                rows = [b["items"][i:i + cols] for i in range(0, len(b["items"]), cols)]
                if len(rows) == 1 and b["kind"] != "labeled" and "color" not in b:
                    # small one-row section: a fixed-width box that can sit beside its neighbours
                    longest = max(letters(i["t"]) for i in b["items"])
                    tw = int(font * (K * longest + 0.5) + 44)
                    tw = max(tw, int(font * 1.3))
                    box = {"sec": b, "items": b["items"], "font": font, "tw": tw,
                           "w": len(b["items"]) * tw + GAP * (len(b["items"]) - 1), "row_h": row_h}
                    prev = parts[-1] if parts else None
                    if prev and prev["type"] == "boxes" and prev["w"] + 40 + box["w"] <= SHEET_W:
                        prev["boxes"].append(box)
                        prev["w"] += 40 + box["w"]
                        prev["h"] = max(prev["h"], row_h + GAP + 52)
                    else:
                        parts.append({"type": "boxes", "boxes": [box], "w": box["w"], "h": row_h + GAP + 52})
                    continue
                for k, r in enumerate(rows):
                    parts.append({"type": "row", "sec": b, "items": r, "cols": cols, "font": font, "w": w,
                                  "h": row_h + GAP, "head": k == 0})
    return parts


def fit_parts(page):
    """Largest scale at which the page fits one screen (down to 0.6), else split."""
    for scale in (1.0, 0.92, 0.84, 0.76, 0.68, 0.6):
        parts = sheet_parts(page, scale)
        if sum(p["h"] + (52 if p.get("head") else 0) for p in parts) <= SHEET_H:
            return parts
    return sheet_parts(page, 0.72)  # too much for one screen: split, keep letters readable


def page_screens(page):
    """Split a page into screens; every screen gets the largest scale at which its own sections fit."""
    has_break = any(b.get("break") for b in page.get("blocks", []) if b.get("type") == "section")
    parts = fit_parts(page)
    if not has_break and sum(p["h"] + (52 if p.get("head") else 0) for p in parts) <= SHEET_H:
        return [parts]
    screens = []
    # decide the screen breaks at the smallest scale (whole sections stay together when they can),
    # then every screen is re-fitted as large as it allows
    for group in paginate(sheet_parts(page, 0.6)):
        secs = []
        for q in group:
            sec = q.get("sec") or (q["boxes"][0]["sec"] if q["type"] == "boxes" else None)
            if q["type"] == "boxes":
                secs.extend(bx["sec"] for bx in q["boxes"])
            elif sec is not None and all(sec is not x for x in secs):
                secs.append(sec)
        whole = all(sum(1 for q in parts if q.get("sec") is sec) == sum(1 for q in group if q.get("sec") is sec)
                    for sec in secs)
        if not whole or not secs:
            screens.append(group)
            continue
        sub = {"page": page["page"], "blocks": [b for b in page["blocks"] if any(b is x for x in secs)]}
        screens.append(fit_parts(sub))
    return screens


def paginate(parts):
    screens, cur, used = [], [], 0
    for i, p in enumerate(parts):
        h = p["h"] + (52 if p.get("head") else 0)
        is_break = bool(p.get("break") or (p.get("sec") and p["sec"].get("break") and p.get("head")))
        if is_break and cur:
            screens.append(cur)
            cur, used = [], 0
        elif p.get("head") and cur:
            sec_h = h + sum(q["h"] for q in parts[i + 1:] if q.get("sec") is p.get("sec") and not q.get("head"))
            if used + sec_h > SHEET_H and sec_h <= SHEET_H:
                screens.append(cur)
                cur, used = [], 0
        if cur and used + h > SHEET_H:
            screens.append(cur)
            cur, used = [], 0
            if p["type"] in ("row", "line") and not p.get("head"):
                p = dict(p, head=True, cont=True)
                h = p["h"] + 52
        cur.append(p)
        used += h
    if cur:
        screens.append(cur)
    return screens


# ---------- html ----------

def label_html(item):
    return f'<small class="lbl">{esc(item["label"])}</small>' if item.get("label") else ""


def tile_html(item, color, font, kind="tile"):
    color = item.get("color") or color
    t = esc(item["t"])
    has_audio = bool(item.get("a"))
    cls = kind + ("" if has_audio else " mute") + (" labeled" if item.get("label") else "")
    return (f'<div class="{cls}" style="background:var(--{color});color:var(--{color}-t)">'
            f'{label_html(item)}<span class="ar" style="font-size:{font}px">{t}</span></div>')


FORM_LABELS = ["Shuru", "Beech", "Aakhir"]


def shape_html(item, color, card_h):
    """Letter card like the book: the alone (mufrad) form on top, its joined forms side by side below."""
    if item["t"] == "ا":
        labels = ["Aakhir", "Laam-alif"]
    else:
        labels = FORM_LABELS[: len(item["forms"])]
    forms = "".join(f'<div class="f"><span class="ar">{esc(f)}</span><small>{l}</small></div>'
                    for f, l in zip(item["forms"], labels))
    mute = "" if item.get("a") else " nosnd"
    return (f'<div class="shp{mute}" style="--c:var(--{color});--t:var(--{color}-t);height:{card_h}px">'
            f'<div class="m ar">{esc(item["t"])}</div><div class="fs">{forms}</div></div>')


def special_part_html(p, ci):
    """HTML for the non-audio layouts: letter-family strips (groups) and letter-form cards (shapes)."""
    if p["type"] == "questions":
        half = (len(p["items"]) + 1) // 2
        qs = "".join(f'<li style="--c:var(--{PALETTE[(ci + k) % 6]});--t:var(--{PALETTE[(ci + k) % 6]}-t)">'
                     f'<b>{it["q"]}</b><span>{esc(it["t"])}</span></li>' for k, it in enumerate(p["items"]))
        return f'<ol class="qs" style="grid-template-rows:repeat({half},auto)">{qs}</ol>'
    if p["type"] == "groups":
        strips = []
        for k, it in enumerate(p["items"]):
            c = PALETTE[(ci + k) % 6]
            cells = "".join(f'<span class="ar">{esc(x)}</span>' for x in it["letters"])
            strips.append(f'<div class="grp" style="--c:var(--{c});--t:var(--{c}-t);--w:{p["cell"]}px">{cells}</div>')
        return '<div class="grps">' + "".join(strips) + "</div>"
    if len(p["items"]) < p["cols"]:
        n_items = len(p["items"])
        cols = p["cols"]
        col_w = f'calc((100% - {cols - 1} * {GAP}px) / {cols})'
        shapes_style = f'grid-template-columns:repeat({n_items},{col_w});justify-content:center'
    else:
        shapes_style = f'grid-template-columns:repeat({p["cols"]},1fr)'
    return (f'<div class="shapes" style="{shapes_style}">'
            + "".join(shape_html(it, PALETTE[(ci + k) % 6], p["card_h"]) for k, it in enumerate(p["items"]))
            + "</div>")


def side_html(page):
    out, chars = [], 0
    for b in page["blocks"]:
        if b["type"] == "title":
            out.append(f'<h3>{esc(b["text"])}</h3>')
            chars += len(b["text"]) + 40
        elif b["type"] == "note":
            out.append(f'<div class="nt">{esc(b["text"])}</div>')
            chars += len(b["text"])
    fs = 28 if chars < 380 else 25 if chars < 560 else 22 if chars < 800 else 19
    hint = '<div class="now">Kisi harf par <b>OK</b> dabayen<br>— Qari sahab ki awaaz me sunen</div>' if chars < 500 else ""
    return f'<div class="side" style="font-size:{fs}px">{"".join(out)}{hint}</div>'


def screen_html(page, parts, idx, total, n_pages_book, color_start):
    blocks = page["blocks"]
    lesson = next((b for b in blocks if b["type"] == "lesson"), None)
    title = " · ".join(lesson["pills"]) if lesson else f"Kitab page {page['page']}"
    modes = {m for b in blocks if b["type"] == "section" for m in b["tracks"]}
    seg = ""
    if len(modes) == 2:
        seg = '<div class="seg"><span class="btn on">Hijje</span><span class="btn ghost">Rawaan</span></div>'
    elif modes:
        seg = f'<div class="seg"><span class="btn on">{"Hijje" if "hijje" in modes else "Rawaan"}</span></div>'
    cont = f' <span class="cont">({idx + 1}/{total})</span>' if total > 1 else ""

    body, ci = [], color_start
    for p in parts:
        if p["type"] == "pills":
            body.append('<div class="pills">' + "".join(f'<span>{esc(x)}</span>' for x in p["pills"]) + "</div>")
            continue
        if p["type"] == "boxes":
            out = []
            for bx in p["boxes"]:
                cells = "".join(tile_html(it, PALETTE[(ci + k) % 6], bx["font"]) for k, it in enumerate(bx["items"]))
                ci += len(bx["items"])
                out.append(f'<div class="box"><div class="sec">{esc(bx["sec"]["heading"])}</div>'
                           f'<div class="grid" style="grid-template-columns:repeat({len(bx["items"])},{bx["tw"]}px);'
                           f'height:{bx["row_h"]}px">{cells}</div></div>')
            body.append('<div class="boxes">' + "".join(out) + "</div>")
            continue
        if p.get("head"):
            h = esc(p["sec"]["heading"]) + (" <i>(jaari)</i>" if p.get("cont") else "")
            body.append(f'<div class="sec">{h}</div>')
        if p["type"] in ("groups", "shapes", "questions"):
            if p["type"] == "questions":
                body.append(f'<div class="sec">{esc(p["sec"]["heading"])}</div>')
            body.append(special_part_html(p, ci))
            ci += len(p["items"])
            continue
        if p["type"] == "line":
            body.append(tile_html(p["item"], PALETTE[ci % 6], p["font"], "line"))
            ci += 1
        else:
            cells = "".join(tile_html(it, PALETTE[(ci + k) % 6], item_font(it["t"], p["w"], p["font"]))
                            for k, it in enumerate(p["items"]))
            ci += len(p["items"])
            if len(p["items"]) < p["cols"]:
                n_items = len(p["items"])
                cols = p["cols"]
                col_w = f'calc((100% - {cols - 1} * {GAP}px) / {cols})'
                grid_style = f'grid-template-columns:repeat({n_items},{col_w});justify-content:center;min-height:{p["h"] - GAP}px'
            else:
                grid_style = f'grid-template-columns:repeat({p["cols"]},1fr);min-height:{p["h"] - GAP}px'
            body.append(f'<div class="grid" style="{grid_style}">{cells}</div>')
    prog = round(100 * page["page"] / n_pages_book)
    return f'''<div class="s">
  <div class="bar"><span class="btn">&#8592; Wapas</span><span class="title">{esc(title)}{cont}</span>{seg}
    <span class="btn go">&#9654; Poora page</span><span class="btn">&#8635; Loop: off</span><span class="btn">Raftaar 1x</span></div>
  <div class="body">{side_html(page)}<div class="sheet">{"".join(body)}</div></div>
  <div class="foot">Page {page["page"]} / {n_pages_book} <div class="prog"><i style="width:{prog}%"></i></div> &#9664; Pichla &nbsp; Agla &#9654;</div>
</div>'''


def home_html(pages):
    first_page = {}
    for p in pages:
        for b in p["blocks"]:
            if b["type"] == "lesson":
                for pill in b["pills"]:
                    m = re.match(r"Sabaq (\d+)", pill)
                    if m:
                        first_page.setdefault(int(m.group(1)), p["page"])
    cards = []
    for i, (n, (name, sample)) in enumerate(SABAQ_NAMES.items()):
        c = PALETTE[i % 6]
        focus = " focus" if n == 3 else ""
        star = '<span class="star">&#9733;</span>' if n <= 2 else ""
        cards.append(f'<div class="card{focus}" style="background:var(--{c});color:var(--{c}-t)">{star}'
                     f'<span class="ar">{esc(sample)}</span><span class="n">Sabaq {n} · page {first_page.get(n, "")}</span>'
                     f'<span class="t">{esc(name)}</span></div>')
    for j, (name, page_no) in enumerate(EXTRA_CARDS):
        c = PALETTE[(len(cards)) % 6]
        cards.append(f'<div class="card" style="background:var(--{c});color:var(--{c}-t)"><span class="ar">✎</span>'
                     f'<span class="n">page {page_no}</span><span class="t">{name}</span></div>')
    return f'''<div class="s">
  <div class="bar"><span class="logo">Aasan Qurani Qaida</span><span class="logo-ar ar">آسان قرآنی قاعدہ</span></div>
  <div class="home"><div class="hello">Assalamu alaikum! Aaj kaunsa sabaq padhenge?</div>
  <div class="cards">{"".join(cards)}</div></div>
</div>'''


CSS = r"""
@font-face{font-family:Ubu;src:url(../web/fonts/Ubuntu-Bold.ttf);font-weight:700}
@font-face{font-family:Ubu;src:url(../web/fonts/Ubuntu-Regular.ttf);font-weight:400}
@font-face{font-family:'Muhammadi Quranic Font';src:url(../web/fonts/fnt.ttf) format('truetype');font-weight:400;font-style:normal}
@font-face{font-family:'fnt';src:url(../web/fonts/fnt.ttf) format('truetype');font-weight:400;font-style:normal}
:root{--cream:#FFF6E0;--sand:#FAEEDA;--orange:#EF9F27;--coral:#D85A30;--green:#1D9E75;
 --pink:#F4C0D1;--pink-t:#72243E;--mint:#9FE1CB;--mint-t:#085041;--sky:#B5D4F4;--sky-t:#0C447C;
 --sun:#FAC775;--sun-t:#633806;--lav:#CECBF6;--lav-t:#3C3489;--leaf:#C0DD97;--leaf-t:#27500A;
 --page:#F3EFE6;--ink:#412402;--muted:#6b6255;--card:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--page:#1d1b18;--ink:#f3e9d8;--muted:#b9ad9a;--card:#2a2723}}
:root[data-theme="dark"]{--page:#1d1b18;--ink:#f3e9d8;--muted:#b9ad9a;--card:#2a2723}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font-family:Ubu,system-ui,sans-serif;padding:24px 16px 60px}
.wrap{max-width:1100px;margin:0 auto}
h1{font-size:28px;margin:0 0 4px}
.lead{color:var(--muted);margin:0 0 14px;line-height:1.5}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 20px}
.toc a{background:var(--card);color:var(--ink);text-decoration:none;border-radius:999px;padding:5px 11px;font-size:13px;border:1px solid #0001}
.cap{font-size:15px;font-weight:700;margin:30px 0 8px;display:flex;gap:10px;align-items:baseline}
.cap small{font-weight:400;color:var(--muted)}
.ar{font-family:'Muhammadi Quranic Font','fnt',"Noto Naskh Arabic","Traditional Arabic","Sakkal Majalla","Arabic Typesetting",serif;direction:rtl;font-weight:400}
.tv{background:#222;border-radius:18px;padding:12px 12px 22px;position:relative}
.tv:after{content:"";position:absolute;left:50%;bottom:6px;width:60px;height:5px;margin-left:-30px;border-radius:3px;background:#444}
.fit{width:100%;aspect-ratio:16/9;overflow:hidden;border-radius:8px;container-type:inline-size}
.s{width:1920px;height:1080px;transform-origin:0 0;transform:scale(calc(100cqw / 1920px));background:var(--cream);display:flex;flex-direction:column;font-family:Ubu,sans-serif;color:#412402}
.bar{height:120px;background:var(--orange);display:flex;align-items:center;gap:20px;padding:0 44px;flex:none}
.logo{font-size:44px;font-weight:700}.logo-ar{margin-left:auto;font-size:52px;color:#633806}
.btn{border-radius:999px;padding:14px 28px;font:700 28px Ubu;background:var(--sand);color:#633806;display:inline-flex;align-items:center;gap:10px;white-space:nowrap}
.btn.on{background:var(--coral);color:#fff}.btn.go{background:var(--green);color:#fff}.btn.ghost{background:transparent}
.seg{display:flex;background:var(--sand);border-radius:999px;padding:5px}.seg .btn{padding:10px 24px}
.title{font-size:32px;font-weight:700;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cont{font-weight:400;color:#854F0B}
.home{flex:1;padding:24px 50px 36px;display:flex;flex-direction:column}
.hello{font-size:34px;color:#854F0B;margin:0 0 20px}
.cards{flex:1;display:grid;grid-template-columns:repeat(9,1fr);grid-template-rows:repeat(3,1fr);gap:18px}
.card{border-radius:30px;display:flex;flex-direction:column;align-items:center;justify-content:center;border:7px solid transparent;position:relative;text-align:center;padding:6px}
.card .ar{font-size:78px;line-height:1.3;white-space:nowrap}.card .n{font-size:21px}.card .t{font-size:25px;font-weight:700;line-height:1.15}
.card.focus{border-color:var(--coral);transform:scale(1.07)}
.star{position:absolute;top:10px;right:16px;font-size:26px}
.body{flex:1;display:flex;min-height:0}
.side{width:440px;background:var(--sand);padding:30px 32px;display:flex;flex-direction:column;gap:14px;line-height:1.42;color:#633806;flex:none;overflow:hidden}
.side h3{margin:4px 0 0;font-size:1.3em;color:#993C1D;line-height:1.2}
.now{margin-top:auto;background:#fff;border-radius:26px;padding:22px;text-align:center;font-size:24px}
.sheet{flex:1;padding:28px 40px;display:flex;flex-direction:column;gap:0;overflow:hidden}
.sec{font-size:28px;font-weight:700;color:#993C1D;display:flex;align-items:center;gap:14px;height:52px;flex:none}
.sec i{font-weight:400;font-style:normal;color:#854F0B}
.sec:after{content:"";flex:1;height:4px;border-radius:2px;background:#EF9F2755}
.boxes{display:flex;direction:rtl;gap:40px;flex:none;align-items:flex-start}.box{direction:ltr;display:flex;flex-direction:column}.box .sec:after{display:none}.box .sec{direction:ltr;justify-content:flex-end;font-size:24px}
.shapes{display:grid;gap:10px 16px;direction:rtl;margin-bottom:12px;flex:none}
.shp{background:var(--c);color:var(--t);border-radius:26px;display:flex;flex-direction:column;align-items:center;padding:0 10px 8px;position:relative}
.shp .m{background:#fff;border:4px solid var(--c);border-top:none;border-radius:0 0 18px 18px;min-width:84px;height:60px;flex:none;display:flex;align-items:center;justify-content:center;font-size:50px;line-height:1;padding:0 14px;margin-bottom:6px}
.shp .fs{flex:1;width:100%;display:flex;direction:rtl;background:#ffffff8c;border-radius:18px;overflow:hidden}
.shp .f{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center}
.shp .f+.f{border-right:3px dashed color-mix(in srgb,var(--t) 30%,transparent)}
.shp .f .ar{font-size:52px;line-height:1.15}
.shp .f small{font-size:17px;line-height:1.2;font-weight:700;opacity:.75;direction:ltr}
.nosnd:after{content:"\1F507";position:absolute;top:10px;left:14px;font-size:18px;filter:grayscale(1);opacity:.6}
.grps{display:flex;direction:rtl;gap:28px;margin-bottom:18px;flex:none}
.grp{display:flex;direction:rtl;background:var(--c);color:var(--t);border-radius:22px;overflow:hidden;border:4px solid var(--c)}
.grp .ar{width:var(--w);height:var(--w);display:flex;align-items:center;justify-content:center;font-size:58px;background:#ffffffa6;line-height:1}
.grp .ar+.ar{border-right:4px solid var(--c)}
.tile.labeled{flex-direction:column;justify-content:flex-start;padding-top:0}
.tile .lbl{align-self:stretch;text-align:center;font:700 22px Ubu,sans-serif;direction:ltr;background:#ffffff8c;padding:8px 6px;margin-bottom:auto;white-space:nowrap}
.tile.labeled .ar{margin:auto 0}
.qs{list-style:none;margin:0;padding:0;display:grid;grid-auto-flow:column;grid-template-columns:1fr 1fr;gap:9px 20px;flex:none}
.qs li{display:flex;align-items:center;gap:14px;background:var(--c);color:var(--t);border-radius:18px;padding:6px 16px;font-size:21px;font-weight:700;line-height:1.25;min-height:56px}
.qs li b{flex:none;width:44px;height:44px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-size:22px}
.grid{display:grid;gap:16px;direction:rtl;margin-bottom:16px;flex:none}
.tile{border-radius:28px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden}
.tile .ar,.line .ar{line-height:1.35;white-space:nowrap}
.line{border-radius:28px;display:flex;align-items:center;justify-content:center;margin-bottom:12px;padding:6px 40px;flex:none}
.mute{opacity:.5}
.mute:after{content:"\1F507";position:absolute;bottom:6px;left:12px;font-size:20px;filter:grayscale(1)}
.pills{display:flex;gap:14px;margin:6px 0 12px;flex:none}
.pills span{background:#412402;color:#FFF6E0;border-radius:999px;padding:8px 26px;font-size:26px;font-weight:700}
.foot{height:84px;background:#fff8;display:flex;align-items:center;gap:20px;padding:0 44px;font-size:26px;color:#854F0B;flex:none}
.prog{flex:1;height:18px;background:var(--sand);border-radius:9px;overflow:hidden}.prog i{display:block;height:100%;background:var(--green)}
body.one{padding:0;background:#000}body.one .wrap{max-width:none}body.one .tv{padding:0;border-radius:0;background:none}
body.one .tv:after,body.one .cap,body.one h1,body.one .lead,body.one .toc{display:none}
body.one .fit{width:1920px;height:1080px;aspect-ratio:auto;border-radius:0;container-type:normal}body.one .s{transform:none}
@media (max-width:600px){body{padding:16px 16px 40px}h1{font-size:22px}}
@page{size:1920px 1080px;margin:0}
body.print{padding:0;background:#fff}body.print .wrap{max-width:none}
body.print h1,body.print .lead,body.print .toc,body.print .cap,body.print .tv:after{display:none}
body.print .screen{break-after:page;page-break-after:always;width:1920px;height:1080px;overflow:hidden}
body.print .tv{padding:0;border-radius:0;background:none}
body.print .fit{width:1920px;height:1080px;aspect-ratio:auto;border-radius:0;container-type:normal}body.print .s{transform:none}
body.print *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
"""

JS = r"""
if(/[?&]check/.test(location.search)){addEventListener('load',function(){var out=[];
document.querySelectorAll('.screen').forEach(function(sc,i){var sh=sc.querySelector('.sheet');
if(sh&&sh.scrollHeight>sh.clientHeight+2)out.push(i+' sheet-overflow '+(sh.scrollHeight-sh.clientHeight));
var sd=sc.querySelector('.side');if(sd&&sd.scrollHeight>sd.clientHeight+2)out.push(i+' side-overflow '+(sd.scrollHeight-sd.clientHeight));
sc.querySelectorAll('.tile,.line').forEach(function(t){var a=t.querySelector('.ar');if(a.scrollWidth>t.clientWidth-8||a.offsetHeight>t.clientHeight+6)out.push(i+' tile '+a.textContent+' '+a.scrollWidth+'/'+t.clientWidth+' h'+a.offsetHeight+'/'+t.clientHeight)});});
var pre=document.createElement('pre');pre.id='chk';pre.textContent='CHK '+out.join(' || ');document.body.appendChild(pre);});}
if(/[?&]print/.test(location.search))document.body.classList.add('print');
(function(){var m=location.search.match(/[?&]s=(\d+)/);if(!m)return;
document.body.classList.add('one');var all=document.querySelectorAll('.screen');
all.forEach(function(e,i){if(i!=+m[1])e.style.display='none'});})();
"""


def main():
    pages = build_content.parse(build_content.SRC.read_text(encoding="utf-8"))
    # assign audio flags the same way the app does
    for p in pages:
        for b in p["blocks"]:
            if b["type"] == "section":
                for it in b["items"]:
                    if b["tracks"]:
                        it["a"] = dict(b["tracks"])
    n_book = 75
    screens = [("Home", "Sabaq chunein", home_html(pages))]
    toc = []
    color = 0
    for p in pages:
        groups = page_screens(p)
        lesson = next((b for b in p["blocks"] if b["type"] == "lesson"), None)
        label = lesson["pills"][0] if lesson else ""
        toc.append((len(screens), p["page"]))
        for gi, g in enumerate(groups):
            sub = f"screen {gi + 1}/{len(groups)}" if len(groups) > 1 else ""
            screens.append((f"Kitab page {p['page']}", f"{label} {sub}".strip(),
                            screen_html(p, g, gi, len(groups), n_book, color)))
        color += 1

    parts = [f'<!doctype html><html lang="ur"><head><meta charset="utf-8">'
             f'<meta name="viewport" content="width=device-width, initial-scale=1">'
             f'<title>Qaida Takhtiyan</title><style>{CSS}</style></head><body><div class="wrap">',
             '<h1>Aasan Qurani Qaida — tamaam takhtiyan (TV design)</h1>',
             f'<p class="lead">Kitab ke {len(pages)} pages, {len(screens) - 1} TV screens (1920×1080). '
             'Zyada content wale pages do screens me bate hain. Halke tile + 🔇 = jis par recording nahi.</p>',
             '<div class="toc">' + "".join(f'<a href="#s{i}">{pg}</a>' for i, pg in toc) + "</div>"]
    for i, (cap, sub, body) in enumerate(screens):
        parts.append(f'<div class="screen" id="s{i}"><div class="cap">{esc(cap)} <small>{esc(sub)}</small></div>'
                     f'<div class="tv"><div class="fit">{body}</div></div></div>')
    parts.append(f"</div><script>{JS}</script></body></html>")
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"{len(pages)} pages -> {len(screens)} screens -> {OUT.relative_to(ROOT)}")
    json.dump([[c, s] for c, s, _ in screens], open(OUT.with_suffix(".index.json"), "w", encoding="utf-8"),
              ensure_ascii=False)


if __name__ == "__main__":
    main()
