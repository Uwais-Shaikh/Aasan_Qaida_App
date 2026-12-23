"""Test Screen 4 in B&W theme with Selenium and verify all divider lines.
"""
import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--window-size=1920,1080')

driver = webdriver.Chrome(options=options)
try:
    print("Loading Screen 4...")
    driver.get("http://localhost:8000/web/index.html?screen=4")
    time.sleep(1.0)

    # Force B&W theme
    driver.execute_script("QaidaApp.applyTheme(true);")
    time.sleep(0.5)

    is_bw = driver.execute_script("return document.body.classList.contains('theme-bw');")
    print("Theme is B&W:", is_bw)
    assert is_bw, "Theme should be theme-bw"

    # Check all .grp elements
    grps = driver.find_elements(By.CSS_SELECTOR, ".grp")
    print(f"Found {len(grps)} .grp containers")

    for g_idx, g in enumerate(grps):
        ars = g.find_elements(By.CSS_SELECTOR, ".ar")
        letters = [a.text for a in ars]
        borders = driver.execute_script("""
            var ars = arguments[0].querySelectorAll('.ar');
            var res = [];
            for (var i = 0; i < ars.length; i++) {
                var s = window.getComputedStyle(ars[i]);
                res.push({
                    char: ars[i].textContent.trim(),
                    borderRight: s.borderRightWidth + ' ' + s.borderRightStyle + ' ' + s.borderRightColor,
                    borderLeft: s.borderLeftWidth + ' ' + s.borderLeftStyle + ' ' + s.borderLeftColor
                });
            }
            return res;
        """, g)

        print(f"\nGroup {g_idx + 1} ({len(ars)} letters: {' '.join(letters)}):")
        for i, b in enumerate(borders):
            print(f"  Letter {i} ('{b['char']}'): border-right='{b['borderRight']}'")
            if i == 0:
                assert '0px' in b['borderRight'], f"First letter {b['char']} should have no border-right"
            else:
                assert '3px' in b['borderRight'] and 'solid' in b['borderRight'], f"Letter {b['char']} (idx {i}) MUST have 3px solid border-right"

    screenshot_path = "C:/Users/admin/.gemini/antigravity/brain/007b7d93-50ff-4739-a05c-bac77dd99533/screen_4_bw_fixed.png"
    driver.save_screenshot(screenshot_path)
    print(f"\nSaved screenshot to {screenshot_path}")
    print("\n>>> ALL DIVIDER LINES IN B&W THEME VERIFIED 100%! <<<")

finally:
    driver.quit()
