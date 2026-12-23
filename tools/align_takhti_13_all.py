"""Complete, unified alignment for Takhti 13 (Idghaam): Tracks 13-1 to 13-4.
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

def align_13_1():
    rule = [0.00, 65.40]
    segs = [
        [65.40, 105.02],
        [105.02, 135.30],
        [135.30, 203.50],
        [203.50, 232.00],
        [232.00, 281.12],
        [281.12, 309.50],
        [309.50, 361.98],
        [361.98, 391.46]
    ]
    save_timing("13-1", rule, segs)

def align_13_2():
    rule = [0.00, 9.50]
    segs = [
        [9.50, 13.94],
        [13.94, 17.18],
        [17.18, 22.09],
        [22.09, 24.99],
        [24.99, 29.23],
        [29.23, 32.54],
        [32.54, 37.00],
        [37.00, 40.44]
    ]
    save_timing("13-2", rule, segs)

def align_13_3():
    rule = [0.00, 76.40]
    segs = [
        [76.40, 129.91],
        [129.91, 148.94],
        [148.94, 208.31],
        [208.31, 261.59],
        [261.59, 293.69],
        [293.69, 342.50],
        [342.50, 367.00],
        [367.00, 412.58],
        [412.58, 479.50]
    ]
    save_timing("13-3", rule, segs)

def align_13_4():
    rule = [0.00, 9.00]
    segs = [
        [9.00, 13.80],
        [13.80, 16.10],
        [16.10, 20.26],
        [20.26, 24.27],
        [24.27, 27.35],
        [27.35, 31.16],
        [31.16, 33.96],
        [33.96, 37.80],
        [37.80, 42.26]
    ]
    save_timing("13-4", rule, segs)

if __name__ == "__main__":
    print("=== Aligning All Takhti 13 Tracks ===")
    align_13_1()
    align_13_2()
    align_13_3()
    align_13_4()
    print("=== Done Aligning Takhti 13 ===")
