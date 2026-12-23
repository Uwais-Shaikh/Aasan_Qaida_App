"""Helper to update item text in content/qaida.txt and rebuild screens and content.
"""
from pathlib import Path
import re, json
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
SRC = ROOT / "content" / "qaida.txt"

def get_track_item_locations():
    src_text = SRC.read_text(encoding="utf-8")
    lines = src_text.splitlines()

    cur_page = None
    block_idx = -1
    cur_section = None
    tracks_items = {} # key -> list of (lineno, kind, ti, tok)

    for lineno, raw in enumerate(lines):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            parts = line[1:].split(None, 1)
            cmd = parts[0]
            rest = parts[1] if len(parts) > 1 else ""
            if cmd == "page":
                cur_page = int(rest)
                block_idx = -1
                cur_section = None
            else:
                block_idx += 1
                if cmd == "section":
                    m = re.search(r"\{([^}]*)\}\s*$", rest)
                    opts = {}
                    if m:
                        for p in m.group(1).split():
                            k, _, v = p.partition("=")
                            opts[k] = v
                    tracks = [opts[k] for k in ("hijje", "rawan") if k in opts]
                    cur_section = {
                        "page": cur_page,
                        "block_idx": block_idx,
                        "kind": opts.get("kind", "grid"),
                        "tracks": tracks,
                    }
                else:
                    cur_section = None
            continue
        
        if cur_section is None:
            continue
        
        kind = cur_section["kind"]
        if kind == "groups":
            if line == "/":
                continue
            toks = line.split()
            for ti, tok in enumerate(toks):
                for trk in cur_section["tracks"]:
                    tracks_items.setdefault(trk, []).append((lineno, "space", ti, tok))
        elif kind == "questions":
            pass
        elif kind == "labeled":
            label, _, ar = line.partition("|")
            for trk in cur_section["tracks"]:
                tracks_items.setdefault(trk, []).append((lineno, "labeled", 1, ar.strip()))
        elif kind == "shapes":
            cells = [c.strip() for c in line.split("|")]
            for trk in cur_section["tracks"]:
                tracks_items.setdefault(trk, []).append((lineno, "shapes", 0, cells[0]))
        elif kind == "lines":
            for trk in cur_section["tracks"]:
                tracks_items.setdefault(trk, []).append((lineno, "line", 0, line))
        elif "|" in line:
            cells = [c.strip() for c in line.split("|")]
            for ti, c in enumerate(cells):
                if c:
                    for trk in cur_section["tracks"]:
                        tracks_items.setdefault(trk, []).append((lineno, "pipe", ti, c))
        else:
            toks = line.split()
            for ti, tok in enumerate(toks):
                for trk in cur_section["tracks"]:
                    tracks_items.setdefault(trk, []).append((lineno, "space", ti, tok))
    return lines, tracks_items

def update_item_text(track_key, item_index, new_text):
    """Updates a single item's text in content/qaida.txt and rebuilds screens."""
    lines, tracks_items = get_track_item_locations()
    if track_key not in tracks_items:
        raise ValueError(f"Track {track_key} not found")
    locs = tracks_items[track_key]
    if item_index < 0 or item_index >= len(locs):
        raise ValueError(f"Item index {item_index} out of bounds for track {track_key}")
    
    lineno, kind, ti, old_tok = locs[item_index]
    if old_tok == new_text:
        return False  # No change needed
    
    raw = lines[lineno]
    if kind == "space":
        toks = raw.split()
        toks[ti] = new_text
        lines[lineno] = " ".join(toks)
    elif kind == "pipe":
        cells = [c.strip() for c in raw.split("|")]
        cells[ti] = new_text
        lines[lineno] = " | ".join(cells)
    elif kind == "labeled":
        label, _, _ = raw.partition("|")
        lines[lineno] = f"{label.strip()} | {new_text}"
    elif kind == "shapes":
        cells = [c.strip() for c in raw.split("|")]
        cells[0] = new_text
        lines[lineno] = " | ".join(cells)
    elif kind == "line":
        lines[lineno] = new_text

    SRC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    rebuild_content_and_screens()
    return True

def update_track_items(track_key, new_items_list):
    """Updates multiple items in track_key if any changed, and rebuilds."""
    lines, tracks_items = get_track_item_locations()
    if track_key not in tracks_items:
        return False
    locs = tracks_items[track_key]
    changed = False

    for idx, new_text in enumerate(new_items_list):
        if idx >= len(locs):
            break
        lineno, kind, ti, old_tok = locs[idx]
        if old_tok != new_text:
            raw = lines[lineno]
            if kind == "space":
                toks = raw.split()
                toks[ti] = new_text
                lines[lineno] = " ".join(toks)
            elif kind == "pipe":
                cells = [c.strip() for c in raw.split("|")]
                cells[ti] = new_text
                lines[lineno] = " | ".join(cells)
            elif kind == "labeled":
                label, _, _ = raw.partition("|")
                lines[lineno] = f"{label.strip()} | {new_text}"
            elif kind == "shapes":
                cells = [c.strip() for c in raw.split("|")]
                cells[0] = new_text
                lines[lineno] = " | ".join(cells)
            elif kind == "line":
                lines[lineno] = new_text
            changed = True

    if changed:
        SRC.write_text("\n".join(lines) + "\n", encoding="utf-8")
        rebuild_content_and_screens()
    return changed

def rebuild_content_and_screens():
    """Runs build_content and build_all_screens, and updates marker_data.js."""
    import build_content
    import build_all_screens

    build_content.main()
    build_all_screens.main()

    # Update marker_data.js so marker.html has the updated text on reload
    marker_data_file = ROOT / "tools" / "marker_data.js"
    if marker_data_file.exists():
        text = marker_data_file.read_text(encoding="utf-8")
        tracks_json = json.loads((ROOT / "content" / "tracks.json").read_text(encoding="utf-8"))
        m = re.search(r"window\.MARKER\s*=\s*(\{.*?\});", text, re.DOTALL)
        if m:
            try:
                marker_obj = json.loads(m.group(1))
                for k, items in tracks_json.items():
                    if k in marker_obj:
                        marker_obj[k]["items"] = [it["t"] for it in items]
                marker_data_file.write_text(
                    "window.MARKER = " + json.dumps(marker_obj, ensure_ascii=False) + ";\n",
                    encoding="utf-8"
                )
            except Exception as e:
                print("Error updating marker_data.js:", e)
