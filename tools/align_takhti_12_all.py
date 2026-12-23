"""Complete, unified alignment for Takhti 12 (Ikhfa): Tracks 12-1 to 12-4.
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

def align_12_1():
    rule = [0.00, 93.60]
    segs = [
        [93.60, 121.03],
        [121.03, 165.62],
        [165.62, 210.59],
        [210.59, 244.27],
        [244.27, 286.00],
        [286.00, 324.18],
        [324.18, 352.66],
        [352.66, 386.69],
        [386.69, 424.63],
        [424.63, 454.26],
        [454.26, 491.68]
    ]
    save_timing("12-1", rule, segs)

def align_12_2():
    rule = [0.00, 11.10]
    segs = [
        [11.50, 16.77],
        [16.77, 21.91],
        [21.91, 27.13],
        [27.13, 31.98],
        [31.98, 37.20],
        [37.20, 41.63],
        [41.63, 46.02],
        [46.02, 50.46],
        [50.46, 55.09],
        [55.09, 59.35],
        [59.35, 64.50]
    ]
    save_timing("12-2", rule, segs)

def align_12_3():
    rule = [0.00, 9.25]
    segs = [
        [9.25, 70.50],
        [70.50, 128.25],
        [128.25, 187.30],
        [187.30, 235.63],
        [235.63, 291.41],
        [291.41, 342.20],
        [342.20, 405.48],
        [405.48, 466.55],
        [466.55, 513.22],
        [513.22, 578.53],
        [578.53, 612.04],
        [612.04, 676.39],
        [676.39, 729.57],
        [729.57, 776.00]
    ]
    save_timing("12-3", rule, segs)

def align_12_4():
    rule = [0.00, 9.25]
    segs = [
        [9.25, 13.96],
        [13.96, 18.88],
        [18.88, 23.78],
        [23.78, 28.88],
        [28.88, 34.00],
        [34.00, 39.70],
        [39.70, 45.64],
        [45.64, 51.62],
        [51.62, 57.66],
        [57.66, 63.53],
        [63.53, 68.62],
        [68.62, 73.93],
        [73.93, 78.44],
        [78.44, 83.11]
    ]
    save_timing("12-4", rule, segs)

if __name__ == "__main__":
    print("=== Aligning All Takhti 12 Tracks ===")
    align_12_1()
    align_12_2()
    align_12_3()
    align_12_4()
    print("=== Done Aligning Takhti 12 ===")
