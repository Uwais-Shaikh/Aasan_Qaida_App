"""Complete, unified alignment for Takhti 14 (Iqlaab): Tracks 14-1 and 14-2.
"""
import os, sys, json

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

ROOT = "c:\\Projects\\qaida-tv"
TIMINGS_DIR = os.path.join(ROOT, "content", "timings")

def save_timing(key, rule_bounds, segs):
    t = {
        "key": key,
        "auto": False,
        "rule": [round(rule_bounds[0], 2), round(rule_bounds[1], 2)],
        "segments": [[round(s[0], 2), round(s[1], 2)] for s in segs]
    }
    out_path = os.path.join(TIMINGS_DIR, f"{key}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(t, f, indent=2, ensure_ascii=False)
    print(f"Saved {key}.json: rule={t['rule']}, {len(t['segments'])} segments")

def align_14_1():
    rule = [0.00, 51.60]
    valleys = [
        88.26, 123.28, 153.16, 182.66, 215.82, 242.70, 278.54, 316.22, 340.30,
        379.62, 402.66, 434.42, 480.52, 521.84, 567.10, 622.46, 658.58, 704.28,
        781.94, 837.58, 892.78
    ]
    segs = []
    prev = 51.60
    for v in valleys:
        segs.append([prev, v])
        prev = v
    save_timing("14-1", rule, segs)

def align_14_2():
    rule = [0.00, 9.60]
    valleys = [
        13.98, 17.48, 21.38, 24.98, 27.98, 32.94, 37.30, 41.48, 45.40,
        49.98, 53.04, 56.56, 60.96, 64.86, 69.34, 73.88, 77.98, 82.78,
        89.48, 93.42, 98.48
    ]
    segs = []
    prev = 9.60
    for v in valleys:
        segs.append([prev, v])
        prev = v
    save_timing("14-2", rule, segs)

if __name__ == "__main__":
    align_14_1()
    align_14_2()
