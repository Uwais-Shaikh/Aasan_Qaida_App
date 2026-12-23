import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import shutil

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--autoplay-policy=no-user-gesture-required')
options.add_argument('--window-size=1920,1080')

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Centered Rows on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    test_screens = [1, 10, 11, 22, 38, 43]

    for s_idx in test_screens:
        driver.execute_script(f"window.QaidaApp.openScreen({s_idx});")
        time.sleep(0.5)

        info = driver.execute_script('''
            var sheet = document.querySelector("#lessonSheet").getBoundingClientRect();
            var grids = document.querySelectorAll("#lessonSheet .grid");
            var results = [];
            for (var i = 0; i < grids.length; i++) {
                var g = grids[i];
                var tiles = g.querySelectorAll(".tile");
                if (tiles.length === 0) continue;
                var first = tiles[0].getBoundingClientRect();
                var last = tiles[tiles.length - 1].getBoundingClientRect();
                var right_margin = sheet.right - first.right;
                var left_margin = last.left - sheet.left;
                var diff = Math.abs(right_margin - left_margin);
                results.append ? null : results.push({
                    row: i,
                    tiles: tiles.length,
                    right_m: Math.round(right_margin),
                    left_m: Math.round(left_margin),
                    diff: Math.round(diff),
                    tile_w: Math.round(first.width)
                });
            }
            return results;
        ''')
        print(f"\nScreen {s_idx}:")
        for r in info:
            centered_status = "CENTERED" if r['diff'] <= 2 else "NOT centered"
            print(f"  Row {r['row']}: {r['tiles']} tiles | tile_w: {r['tile_w']}px | left_m: {r['left_m']}px | right_m: {r['right_m']}px -> {centered_status}")
            assert r['diff'] <= 2, f"Row {r['row']} on Screen {s_idx} is not centered: diff={r['diff']}px"

    # Take screenshot of Screen 10
    driver.execute_script("window.QaidaApp.openScreen(10);")
    time.sleep(0.5)
    driver.save_screenshot('tools/screenshot_screen_10_after_fix.png')
    shutil.copy('tools/screenshot_screen_10_after_fix.png', r'C:\Users\admin\.gemini\antigravity\brain\007b7d93-50ff-4739-a05c-bac77dd99533\screenshot_screen_10_after_fix.png')

    print("\n>>> ALL TESTED SCREENS ARE PERFECTLY CENTER-ALIGNED! <<<")

finally:
    driver.quit()
