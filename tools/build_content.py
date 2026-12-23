"""Parse content/qaida.txt into web/data/content.js (window.QAIDA = {...}).

Syntax of qaida.txt (one directive per line, '#' starts a comment line):

  @page 11                      new book page (number printed at the bottom of the book page)
  @lesson 3/1 Hijje | 3/2 Rawan  heading pill(s) shown on the page; '|' separates pills
  @title Harakaat               coloured sub-heading
  @note Roman text              explanation paragraph (Roman Urdu)
  @section Zabar {cols=6 hijje=3-1 rawan=3-2 kind=grid size=xl}
  اَ بَ تَ ثَ                    item rows; items split on '|' when present, else on spaces

Section options:
  cols   tiles per row (default 4)
  kind   grid (default) | lines (one wide tile per line, for phrases/ayaat)
         | groups (one joined strip of letter boxes per line, e.g. letter families; '/' = new row)
         | questions (one Roman question per line, shown as a numbered list; no audio)
         | labeled (one tile per line: "Roman label | arabic", label shown above the Arabic)
         | shapes (one card per line: "mufrad | ibtidaai | darmiyaani | aakhiri" letter forms)
  size   s | m | l | xl  Arabic font size of the tiles
  color  pink | mint | sky | sun | lav | leaf  one colour for every tile of the section
         (e.g. laam pur = sun, laam baareek = sky), instead of the rotating palette
  hijje / rawan   recording key (recordings/SABAQ NO-<key>.mp3). Items of all sections that
                  share a key are numbered in book order; that order must match the recording.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "qaida.txt"
OUT = ROOT / "web" / "data" / "content.js"
TRACKS_OUT = ROOT / "content" / "tracks.json"

OPT_RE = re.compile(r"\{([^}]*)\}\s*$")


def parse_opts(text):
    m = OPT_RE.search(text)
    if not m:
        return text.strip(), {}
    opts = {}
    for part in m.group(1).split():
        k, _, v = part.partition("=")
        opts[k] = v
    return text[: m.start()].strip(), opts


def parse(src_text):
    pages = []
    page = None
    section = None
    for lineno, raw in enumerate(src_text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            cmd, _, rest = line[1:].partition(" ")
            rest = rest.strip()
            section = None
            if cmd == "page":
                page = {"page": int(rest), "blocks": []}
                pages.append(page)
                continue
            if page is None:
                sys.exit(f"line {lineno}: @{cmd} before @page")
            if cmd == "lesson":
                page["blocks"].append({"type": "lesson", "pills": [p.strip() for p in rest.split("|")]})
            elif cmd == "title":
                page["blocks"].append({"type": "title", "text": rest})
            elif cmd == "note":
                page["blocks"].append({"type": "note", "text": rest})
            elif cmd == "section":
                heading, opts = parse_opts(rest)
                section = {
                    "type": "section",
                    "heading": heading,
                    "cols": int(opts.get("cols", 4)),
                    "kind": opts.get("kind", "grid"),
                    "size": opts.get("size", "l"),
                    "tracks": {k: opts[k] for k in ("hijje", "rawan") if k in opts},
                    "items": [],
                }
                if "color" in opts:
                    section["color"] = opts["color"]
                if "break" in opts:
                    section["break"] = True
                page["blocks"].append(section)
            else:
                sys.exit(f"line {lineno}: unknown directive @{cmd}")
            continue
        if section is None:
            sys.exit(f"line {lineno}: item row outside a @section: {line}")
        if section["kind"] == "groups":
            if line == "/":  # row break, layout only
                section["items"].append({"t": "/", "letters": [], "br": True})
                continue
            section["items"].append({"t": line, "letters": line.split()})
            continue
        if section["kind"] == "questions":
            section["items"].append({"t": line, "q": len(section["items"]) + 1})
            continue
        if section["kind"] == "labeled":
            label, _, ar = line.partition("|")
            section["items"].append({"t": ar.strip(), "label": label.strip()})
            continue
        if section["kind"] == "shapes":
            cells = [c.strip() for c in line.split("|")]
            section["items"].append({"t": cells[0], "forms": cells[1:]})
            continue
        if section["kind"] == "lines":
            cells = [line]
        elif "|" in line:
            cells = [c.strip() for c in line.split("|")]
        else:
            cells = line.split()
        for c in cells:
            if c:
                item = {"t": c}
                if "color" in section:
                    item["color"] = section["color"]
                section["items"].append(item)
    return pages


def main():
    pages = parse(SRC.read_text(encoding="utf-8"))

    # Number items per recording track, in book order.
    tracks = {}
    lessons = []
    for p in pages:
        for si, b in enumerate(p["blocks"]):
            if b["type"] == "lesson":
                for pill in b["pills"]:
                    lessons.append({"label": pill, "page": p["page"]})
            if b["type"] != "section":
                continue
            for item_i, item in enumerate(b["items"]):
                item["id"] = f"p{p['page']}s{si}i{item_i}"
                for mode, key in b["tracks"].items():
                    lst = tracks.setdefault(key, [])
                    lst.append({"id": item["id"], "t": item["t"], "page": p["page"]})
                    item.setdefault("a", {})[mode] = [key, len(lst) - 1]

    data = {"pages": pages, "lessons": lessons}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("window.QAIDA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    TRACKS_OUT.write_text(json.dumps(tracks, ensure_ascii=False, indent=1), encoding="utf-8")
    n_items = sum(len(b["items"]) for p in pages for b in p["blocks"] if b["type"] == "section")
    print(f"{len(pages)} pages, {n_items} items, {len(tracks)} recording tracks -> {OUT.relative_to(ROOT)}")
    for k, v in sorted(tracks.items(), key=lambda kv: [int(x) for x in kv[0].split("-")]):
        print(f"  track {k}: {len(v)} items")


if __name__ == "__main__":
    main()
