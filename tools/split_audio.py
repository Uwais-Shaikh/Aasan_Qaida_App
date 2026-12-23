"""Cut each page recording into one clip per item and generate per-letter timing parts.

  recordings/SABAQ NO-<key>.mp3   page recording made by the Qari (key like 3-1)
  content/tracks.json             item order per key (written by build_content.py)
  content/timings/<key>.json      timings and per-letter parts for each item.
                                  Created automatically from silence gaps; fix with tools/marker.html
                                  and run this script again.

Writes web/audio/<key>/<n>.mp3, web/data/audio.js, web/data/timings.js and tools/marker_data.js.

  py tools/split_audio.py               cut every recording and compute parts
  py tools/split_audio.py --track 1-1   cut only track 1-1 (runs in 1-2 seconds)
  py tools/split_audio.py --auto 3-1    forget saved timings for 3-1 and re-detect them
"""
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

# Import Arabic timing utilities
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arabic_timing

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / "recordings"
TIMINGS = ROOT / "content" / "timings"
OUT_AUDIO = ROOT / "web" / "audio"
SR = 16000
HOP = 0.01  # 10 ms analysis frames
PAD = 0.06  # keep a little air around every clip


def key_of(path):
    m = re.match(r"SABAQ[ _]NO-(\d+)-(\d+)", path.stem, re.I)
    return f"{int(m.group(1))}-{int(m.group(2))}" if m else None


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def envelope(x):
    hop = int(SR * HOP)
    n = len(x) // hop
    frames = x[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-10)
    return 20 * np.log10(rms)


def auto_segments(db, count, start_sec=0.0):
    """Split at the count-1 longest pauses so that the recording yields `count` clips."""
    valid_db = db[db > -75]
    if len(valid_db) == 0:
        valid_db = db
    floor = np.percentile(valid_db, 10)
    peak = np.percentile(valid_db, 95)
    voiced = db > floor + 0.35 * (peak - floor)
    idx = np.flatnonzero(voiced)
    if len(idx) == 0:
        return []
    start_frame = int(start_sec / HOP)
    post_idx = idx[idx >= start_frame]
    if len(post_idx) == 0:
        post_idx = idx
    first, last = post_idx[0], post_idx[-1]
    gaps = []
    i = first
    while i <= last:
        if not voiced[i]:
            j = i
            while j <= last and not voiced[j]:
                j += 1
            gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    cut = sorted(sorted(gaps, reverse=True)[: max(count - 1, 0)], key=lambda g: g[1])
    bounds = [first] + [x for g in cut for x in (g[1], g[2])] + [last + 1]
    segs = [[round(bounds[k] * HOP, 2), round(bounds[k + 1] * HOP, 2)] for k in range(0, len(bounds), 2)]
    return segs


def detect_item_parts(clip_audio, text, is_hijje, duration):
    """Detect or generate per-letter timing parts inside a clip."""
    clusters = arabic_timing.split_clusters(text)
    n = len(clusters)
    dur = max(duration, 0.5)

    if n <= 1:
        say = arabic_timing.describe_cluster(clusters[0]) if clusters else text
        return [{
            "letters": [0],
            "start": 0.0,
            "end": round(dur, 2),
            "say": say,
            "whole": True
        }]

    parts = []
    if is_hijje:
        # Hijje mode: N spelling steps + 1 whole word step = N + 1 steps
        step_count = n
        letter_total_dur = dur * 0.72
        step_dur = letter_total_dur / step_count
        cur_t = 0.0

        for i in range(n):
            s_t = round(cur_t, 2)
            e_t = round(cur_t + step_dur, 2)
            parts.append({
                "letters": [i],
                "start": s_t,
                "end": e_t,
                "say": arabic_timing.describe_cluster(clusters[i])
            })
            cur_t += step_dur

        # Final whole word step
        parts.append({
            "letters": list(range(n)),
            "start": round(cur_t, 2),
            "end": round(dur, 2),
            "say": "= " + arabic_timing.romanize_word(text),
            "whole": True
        })
    else:
        # Rawaan mode: fluent reading, evenly highlight letters
        step_dur = dur / n
        cur_t = 0.0
        for i in range(n):
            parts.append({
                "letters": [i],
                "start": round(cur_t, 2),
                "end": round(cur_t + step_dur, 2),
                "say": arabic_timing.romanize_word(text),
                "whole": (i == n - 1)
            })
            cur_t += step_dur

    return parts


def cut_clip(src, start, end, dst):
    for attempt in range(6):
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(src),
                            "-ac", "1", "-ar", "44100", "-b:a", "64k",
                            "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", str(dst)], check=True)
            return
        except subprocess.CalledProcessError as e:
            if attempt == 5:
                raise e
            time.sleep(0.5 * (attempt + 1))


def process_track(key, rec_path, tracks, force_auto=False):
    """Processes a single recording: detects segments, parts, cuts audio, computes waveform peaks."""
    if key not in tracks:
        print(f"skip {key}: no section in qaida.txt uses track {key}")
        return None, None, None

    items = tracks[key]
    x = decode(rec_path)
    db = envelope(x)
    duration = round(len(x) / SR, 2)
    tfile = TIMINGS / f"{key}.json"

    is_hijje = (int(key.split("-")[1]) % 2 == 1) and key not in ("10-9",)

    saved_data = {}
    if tfile.exists() and not force_auto:
        try:
            saved_data = json.loads(tfile.read_text(encoding="utf-8"))
            segs = saved_data.get("segments", [])
            source = "saved"
        except Exception:
            segs = []
            source = "auto"
    else:
        segs = []
        source = "auto"

    if not segs:
        segs = auto_segments(db, len(items))
        source = "auto"

    if len(segs) != len(items):
        print(f"  WARNING {key}: {len(segs)} segments for {len(items)} items")

    parts_per_item = saved_data.get("parts", {})
    rule = saved_data.get("rule", None)
    intro = saved_data.get("intro", None)
    has_rule = bool(rule and len(rule) == 2 and rule[1] > rule[0])
    has_intro = bool(intro and len(intro) == 2 and intro[1] > intro[0])
    n = min(len(segs), len(items))

    for i in range(n):
        s, e = segs[i]
        dur = round(e - s, 2)
        str_i = str(i)
        if str_i in parts_per_item and not force_auto:
            pass
        else:
            p_list = detect_item_parts(None, items[i]["t"], is_hijje, dur)
            parts_per_item[str_i] = p_list

    out_json = {
        "key": key,
        "auto": (source == "auto"),
        "rule": rule,
        "segments": segs,
        "parts": parts_per_item
    }
    if intro is not None:
        out_json["intro"] = intro
    tfile.write_text(json.dumps(out_json, ensure_ascii=False, indent=1), encoding="utf-8")

    out = OUT_AUDIO / key
    out.mkdir(parents=True, exist_ok=True)

    if has_rule:
        cut_clip(rec_path, max(0, rule[0] - PAD), min(duration, rule[1] + PAD), out / "rule.mp3")
    if has_intro:
        cut_clip(rec_path, max(0, intro[0] - PAD), min(duration, intro[1] + PAD), out / "intro.mp3")

    for i in range(n):
        s, e = segs[i]
        cut_clip(rec_path, max(0, s - PAD), min(duration, e + PAD), out / f"{i}.mp3")

    valid_names = {f"{i}.mp3" for i in range(n)}
    if has_rule:
        valid_names.add("rule.mp3")
    if has_intro:
        valid_names.add("intro.mp3")
    for extra in out.glob("*.mp3"):
        if extra.name not in valid_names:
            try:
                extra.unlink()
            except Exception:
                pass

    step = 4
    peaks = db[: len(db) // step * step].reshape(-1, step).max(axis=1)
    peaks = np.clip((peaks + 60) / 60, 0, 1)
    marker_info = {
        "file": rec_path.name,
        "duration": duration,
        "rule": rule,
        "intro": intro,
        "segments": segs,
        "items": [it["t"] for it in items],
        "peaks": [round(float(p), 2) for p in peaks],
        "peakRate": 1 / (HOP * step)
    }
    rule_msg = " [has rule]" if has_rule else ""
    intro_msg = " [has intro]" if has_intro else ""
    print(f"{key}: {n}/{len(items)} clips{rule_msg}{intro_msg} ({source} timings, {duration}s)")
    return n, parts_per_item, marker_info, has_rule, has_intro


def load_existing_data():
    """Load existing data files if present so single-track update doesn't erase other tracks."""
    counts = {}
    rules = {}
    intros = {}
    timings = {}
    marker = {}

    audio_file = ROOT / "web" / "data" / "audio.js"
    if audio_file.exists():
        try:
            raw = audio_file.read_text(encoding="utf-8").strip()
            m_c = re.search(r"window\.QAIDA_AUDIO\s*=\s*(\{.*?\});", raw, re.DOTALL)
            m_r = re.search(r"window\.QAIDA_RULES\s*=\s*(\{.*?\});", raw, re.DOTALL)
            m_i = re.search(r"window\.QAIDA_INTROS\s*=\s*(\{.*?\});", raw, re.DOTALL)
            if m_c:
                counts = json.loads(m_c.group(1))
            if m_r:
                rules = json.loads(m_r.group(1))
            if m_i:
                intros = json.loads(m_i.group(1))
        except Exception:
            pass

    timings_file = ROOT / "web" / "data" / "timings.js"
    if timings_file.exists():
        try:
            raw = timings_file.read_text(encoding="utf-8").strip()
            raw = re.sub(r"^window\.QAIDA_TIMINGS\s*=\s*", "", raw).rstrip(";")
            timings = json.loads(raw)
        except Exception:
            pass

    marker_file = ROOT / "tools" / "marker_data.js"
    if marker_file.exists():
        try:
            raw = marker_file.read_text(encoding="utf-8").strip()
            raw = re.sub(r"^window\.MARKER\s*=\s*", "", raw).rstrip(";")
            marker = json.loads(raw)
        except Exception:
            pass

    return counts, rules, intros, timings, marker


def save_data(counts, rules, intros, timings, marker):
    (ROOT / "web" / "data" / "audio.js").write_text(
        "window.QAIDA_AUDIO = " + json.dumps(counts) + ";\n" +
        "window.QAIDA_RULES = " + json.dumps(rules) + ";\n" +
        "window.QAIDA_INTROS = " + json.dumps(intros) + ";\n", encoding="utf-8")
    (ROOT / "web" / "data" / "timings.js").write_text(
        "window.QAIDA_TIMINGS = " + json.dumps(timings, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    (ROOT / "tools" / "marker_data.js").write_text(
        "window.MARKER = " + json.dumps(marker, ensure_ascii=False) + ";\n", encoding="utf-8")


def main():
    tracks = json.loads((ROOT / "content" / "tracks.json").read_text(encoding="utf-8"))
    TIMINGS.mkdir(parents=True, exist_ok=True)

    single_track = None
    if "--track" in sys.argv:
        single_track = sys.argv[sys.argv.index("--track") + 1]

    force_auto = set(sys.argv[sys.argv.index("--auto") + 1:]) if "--auto" in sys.argv else set()

    if single_track:
        # Fast update for just one track
        print(f"Processing single track {single_track}...")
        rec_path = None
        for r in REC.glob("*.mp3"):
            if key_of(r) == single_track:
                rec_path = r
                break
        if not rec_path:
            print(f"ERROR: Recording for track {single_track} not found in recordings/")
            sys.exit(1)

        counts, rules, intros, timings, marker = load_existing_data()
        n, parts, marker_info, has_rule, has_intro = process_track(single_track, rec_path, tracks, force_auto=(single_track in force_auto))
        if n is not None:
            counts[single_track] = n
            rules[single_track] = has_rule
            intros[single_track] = has_intro
            timings[single_track] = parts
            marker[single_track] = marker_info
            save_data(counts, rules, intros, timings, marker)
            print(f"Track {single_track} successfully updated in all data files and sliced.")
        return

    # Full batch processing
    counts, rules, intros, marker = {}, {}, {}, {}
    all_timings_data = {}

    for rec in sorted(REC.glob("*.mp3")):
        key = key_of(rec)
        if not key or key not in tracks:
            continue
        n, parts, marker_info, has_rule, has_intro = process_track(key, rec, tracks, force_auto=(key in force_auto))
        if n is not None:
            counts[key] = n
            rules[key] = has_rule
            intros[key] = has_intro
            all_timings_data[key] = parts
            marker[key] = marker_info

    save_data(counts, rules, intros, all_timings_data, marker)
    print("Generated web/data/audio.js, web/data/timings.js, and tools/marker_data.js successfully.")


if __name__ == "__main__":
    main()
