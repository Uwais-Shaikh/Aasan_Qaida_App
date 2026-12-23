"""Selenium automated playback and centering test for Takhti 14 (Screen 66).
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
    print("=== Testing Takhti 14 Interactive Playback and Layout on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # =========================================================================
    # Screen 66 (Page 58: Iqlaab - 21 tiles)
    # =========================================================================
    print("\n--- Testing Screen 66 (Page 58: Iqlaab) ---")
    driver.execute_script("window.QaidaApp.openScreen(66);")
    time.sleep(0.5)

    tiles66 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 66 total tiles: {len(tiles66)}")
    assert len(tiles66) == 21, f"Expected 21 tiles on Screen 66, got {len(tiles66)}"

    # Check centered layout on the 6th grid (the single item 21st tile)
    last_grid_justify66 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var last = grids[grids.length - 1];
        return last ? window.getComputedStyle(last).justifyContent : null;
    """)
    print(f"Screen 66 last grid (single-item row) justify-content: {last_grid_justify66}")
    assert last_grid_justify66 == 'center', f"Expected center justify-content, got {last_grid_justify66}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 66 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (اِذِ انْۢبَعَثَ) in Hijje
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 0 (اِذِ انْۢبَعَثَ - hijje): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'اِذِ انْۢبَعَثَ'

    # Click Tile 8 (مِنْۢ بَنِيْ) in Hijje
    click_tile(driver, 8)
    time.sleep(0.4)
    info8 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 8 (مِنْۢ بَنِيْ - hijje): {info8}")
    assert info8['isPlaying'] and info8['text'] == 'مِنْۢ بَنِيْ'

    # Click Tile 20 (سَمِيْعًاۢ بَصِيْرًا - in centered row) in Hijje
    click_tile(driver, 20)
    time.sleep(0.4)
    info20 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 20 (سَمِيْعًاۢ بَصِيْرًا - hijje): {info20}")
    assert info20['isPlaying'] and info20['text'] == 'سَمِيْعًاۢ بَصِيْرًا'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)
    curr_mode = driver.execute_script("return QaidaApp.getCurrentMode ? QaidaApp.getCurrentMode() : 'rawan';")
    print(f"Screen 66 Mode switched to: {curr_mode}")

    # Click Tile 0 in Rawaan
    click_tile(driver, 0)
    time.sleep(0.4)
    info0_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 0 (اِذِ انْۢبَعَثَ - rawan): {info0_r}")
    assert info0_r['isPlaying'] and info0_r['text'] == 'اِذِ انْۢبَعَثَ'

    # Click Tile 8 in Rawaan
    click_tile(driver, 8)
    time.sleep(0.4)
    info8_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 8 (مِنْۢ بَنِيْ - rawan): {info8_r}")
    assert info8_r['isPlaying'] and info8_r['text'] == 'مِنْۢ بَنِيْ'

    # Click Tile 20 in Rawaan
    click_tile(driver, 20)
    time.sleep(0.4)
    info20_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 66 Tile 20 (سَمِيْعًاۢ بَصِيْرًا - rawan): {info20_r}")
    assert info20_r['isPlaying'] and info20_r['text'] == 'سَمِيْعًاۢ بَصِيْرًا'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL TAKHTI 14 PLAYBACK AND LAYOUT TESTS PASSED 100%! <<<")

finally:
    driver.quit()
