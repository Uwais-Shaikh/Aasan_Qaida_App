"""Selenium automated playback and centering test for Takhti 11 (Screens 60, 61).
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
    print("=== Testing Takhti 11 Interactive Playback and Layout on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # =========================================================================
    # Screen 60 (Page 52: Noon Saakin Izhaar - 18 tiles)
    # =========================================================================
    print("\n--- Testing Screen 60 (Page 52: Noon Saakin Izhaar) ---")
    driver.execute_script("window.QaidaApp.openScreen(60);")
    time.sleep(0.5)

    tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 60 tiles: {len(tiles)}")
    assert len(tiles) == 18, f"Expected 18 tiles on Screen 60, got {len(tiles)}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 60 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (عَنْ اَمْرِيْ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 60 Tile 0 (عَنْ اَمْرِيْ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'عَنْ اَمْرِيْ'

    # Click Tile 9 (مِنْ اَيِّ)
    click_tile(driver, 9)
    time.sleep(0.4)
    info9 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 60 Tile 9 (مِنْ اَيِّ): {info9}")
    assert info9['isPlaying'] and info9['text'] == 'مِنْ اَيِّ'

    # Click Tile 17 (يَنْهٰى)
    click_tile(driver, 17)
    time.sleep(0.4)
    info17 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 60 Tile 17 (يَنْهٰى): {info17}")
    assert info17['isPlaying'] and info17['text'] == 'يَنْهٰى'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)
    curr_mode = driver.execute_script("return QaidaApp.getCurrentMode ? QaidaApp.getCurrentMode() : 'rawan';")
    print(f"Screen 60 Mode switched to: {curr_mode}")

    # Click Tile 0 in Rawaan
    click_tile(driver, 0)
    time.sleep(0.4)
    info0_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 60 Tile 0 (عَنْ اَمْرِيْ - rawan): {info0_r}")
    assert info0_r['isPlaying'] and info0_r['text'] == 'عَنْ اَمْرِيْ'
    driver.execute_script("QaidaPlayer.stop();")

    # =========================================================================
    # Screen 61 (Page 53: Tanween Izhaar - 17 tiles)
    # =========================================================================
    print("\n--- Testing Screen 61 (Page 53: Tanween Izhaar) ---")
    driver.execute_script("window.QaidaApp.openScreen(61);")
    time.sleep(0.5)

    tiles61 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 61 tiles: {len(tiles61)}")
    assert len(tiles61) == 17, f"Expected 17 tiles on Screen 61, got {len(tiles61)}"

    # Check centered layout on the last row
    last_grid_justify = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var last = grids[grids.length - 1];
        return last ? window.getComputedStyle(last).justifyContent : null;
    """)
    print(f"Screen 61 last row justify-content: {last_grid_justify}")
    assert last_grid_justify == 'center', f"Expected center justify-content, got {last_grid_justify}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 61 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (وَلَيَالٍ عَشْرٍ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info61_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 61 Tile 0 (وَلَيَالٍ عَشْرٍ): {info61_0}")
    assert info61_0['isPlaying'] and info61_0['text'] == 'وَلَيَالٍ عَشْرٍ'

    # Click Tile 8 (حَاسِدٍ اِذَا)
    click_tile(driver, 8)
    time.sleep(0.4)
    info61_8 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 61 Tile 8 (حَاسِدٍ اِذَا): {info61_8}")
    assert info61_8['isPlaying'] and info61_8['text'] == 'حَاسِدٍ اِذَا'

    # Click Tile 16 (ذَرَّةٍ خَيْرًا - in centered last row)
    click_tile(driver, 16)
    time.sleep(0.4)
    info61_16 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 61 Tile 16 (ذَرَّةٍ خَيْرًا): {info61_16}")
    assert info61_16['isPlaying'] and info61_16['text'] == 'ذَرَّةٍ خَيْرًا'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL LOCALHOST INTERACTIVE TESTS FOR TAKHTI 11 PASSED SUCCESSFULLY! <<<")

finally:
    driver.quit()
