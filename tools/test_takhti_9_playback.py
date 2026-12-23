"""Selenium automated playback and centered-row test for Takhti 9 (Qalqala: Screen 53).
"""
import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--autoplay-policy=no-user-gesture-required')
options.add_argument('--window-size=1920,1080')

def click_tile(driver, idx):
    driver.execute_script("var t = document.querySelectorAll('#lessonSheet .tile')[arguments[0]]; if (t) t.click();", idx)

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Takhti 9 (Qalqala) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # Screen 53 (Sabaq 9/1 & 9/2 - Page 47: 29 tiles)
    print("\n--- Testing Screen 53 (Page 47: Qalqala) ---")
    driver.execute_script("window.QaidaApp.openScreen(53);")
    time.sleep(0.5)

    tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 53 tiles: {len(tiles)}")
    assert len(tiles) == 29, f"Expected 29 tiles on Screen 53, got {len(tiles)}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 53 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (ذُقْ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 53 Tile 0 (ذُقْ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'ذُقْ'

    # Click Tile 14 (وَسَطْنَ)
    click_tile(driver, 14)
    time.sleep(0.4)
    info14 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 53 Tile 14 (وَسَطْنَ): {info14}")
    assert info14['isPlaying'] and info14['text'] == 'وَسَطْنَ'

    # Click Tile 20 (فَجْرِ - centered row item 0)
    click_tile(driver, 20)
    time.sleep(0.4)
    info20 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 53 Tile 20 (فَجْرِ): {info20}")
    assert info20['isPlaying'] and info20['text'] == 'فَجْرِ'

    # Click Tile 28 (يُدْرِيْكَ - last item)
    click_tile(driver, 28)
    time.sleep(0.4)
    info28 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 53 Tile 28 (يُدْرِيْكَ): {info28}")
    assert info28['isPlaying'] and info28['text'] == 'يُدْرِيْكَ'
    driver.execute_script("QaidaPlayer.stop();")

    # Verify horizontal centering of partial row (Row 5 has 4 items in a 5-col grid)
    geom = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var g = grids[grids.length - 1]; // last grid has 4 items
        var gr = g.getBoundingClientRect();
        var ts = g.querySelectorAll('.tile');
        var first = ts[0].getBoundingClientRect();
        var last = ts[ts.length - 1].getBoundingClientRect();
        var minLeft = Math.min(first.left, last.left);
        var maxRight = Math.max(first.right, last.right);
        var leftMargin = minLeft - gr.left;
        var rightMargin = gr.right - maxRight;
        var diff = Math.abs(rightMargin - leftMargin);
        return {
            tileCount: ts.length,
            leftMargin: Math.round(leftMargin),
            rightMargin: Math.round(rightMargin),
            diff: Math.round(diff)
        };
    """)
    print(f"Screen 53 Centered Row 4-item geometry: {geom}")
    # Note: When player toolbar is visible, vertical scrollbar can affect bounding client rect by ~11px
    assert geom['diff'] <= 15, f"Row not centered: {geom}"

    print("\n>>> ALL TAKHTI 9 PLAYBACK & CENTERING TESTS PASSED 100%! <<<")
finally:
    driver.quit()
