"""Selenium automated playback and centering test for Takhti 12 (Screens 62, 63).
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
    print("=== Testing Takhti 12 Interactive Playback and Layout on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # =========================================================================
    # Screen 62 (Page 54: Noon Saakin Ikhfa - 11 tiles)
    # =========================================================================
    print("\n--- Testing Screen 62 (Page 54: Noon Saakin Ikhfa) ---")
    driver.execute_script("window.QaidaApp.openScreen(62);")
    time.sleep(0.5)

    tiles62 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 62 tiles: {len(tiles62)}")
    assert len(tiles62) == 11, f"Expected 11 tiles on Screen 62, got {len(tiles62)}"

    # Check centered layout on the last row
    last_grid_justify62 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var last = grids[grids.length - 1];
        return last ? window.getComputedStyle(last).justifyContent : null;
    """)
    print(f"Screen 62 last row justify-content: {last_grid_justify62}")
    assert last_grid_justify62 == 'center', f"Expected center justify-content, got {last_grid_justify62}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 62 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (مَنْ تَابَ) in Hijje
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 62 Tile 0 (مَنْ تَابَ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'مَنْ تَابَ'

    # Click Tile 5 (مِنْ سَبِيْلٍ)
    click_tile(driver, 5)
    time.sleep(0.4)
    info5 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 62 Tile 5 (مِنْ سَبِيْلٍ): {info5}")
    assert info5['isPlaying'] and info5['text'] == 'مِنْ سَبِيْلٍ'

    # Click Tile 10 (مِنْ ظَهِيْرٍ - in centered last row)
    click_tile(driver, 10)
    time.sleep(0.4)
    info10 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 62 Tile 10 (مِنْ ظَهِيْرٍ): {info10}")
    assert info10['isPlaying'] and info10['text'] == 'مِنْ ظَهِيْرٍ'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)
    curr_mode = driver.execute_script("return QaidaApp.getCurrentMode ? QaidaApp.getCurrentMode() : 'rawan';")
    print(f"Screen 62 Mode switched to: {curr_mode}")

    # Click Tile 0 in Rawaan
    click_tile(driver, 0)
    time.sleep(0.4)
    info0_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 62 Tile 0 (مَنْ تَابَ - rawan): {info0_r}")
    assert info0_r['isPlaying'] and info0_r['text'] == 'مَنْ تَابَ'

    # Click Tile 10 in Rawaan
    click_tile(driver, 10)
    time.sleep(0.4)
    info10_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 62 Tile 10 (مِنْ ظَهِيْرٍ - rawan): {info10_r}")
    assert info10_r['isPlaying'] and info10_r['text'] == 'مِنْ ظَهِيْرٍ'
    driver.execute_script("QaidaPlayer.stop();")

    # =========================================================================
    # Screen 63 (Page 55: Tanween Ikhfa - 14 tiles)
    # =========================================================================
    print("\n--- Testing Screen 63 (Page 55: Tanween Ikhfa) ---")
    driver.execute_script("window.QaidaApp.openScreen(63);")
    time.sleep(0.5)

    tiles63 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 63 tiles: {len(tiles63)}")
    assert len(tiles63) == 14, f"Expected 14 tiles on Screen 63, got {len(tiles63)}"

    # Check centered layout on the last row
    last_grid_justify63 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var last = grids[grids.length - 1];
        return last ? window.getComputedStyle(last).justifyContent : null;
    """)
    print(f"Screen 63 last row justify-content: {last_grid_justify63}")
    assert last_grid_justify63 == 'center', f"Expected center justify-content, got {last_grid_justify63}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 63 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (شَجَرَةً تَخْرُجُ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info63_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 63 Tile 0 (شَجَرَةً تَخْرُجُ): {info63_0}")
    assert info63_0['isPlaying'] and info63_0['text'] == 'شَجَرَةً تَخْرُجُ'

    # Click Tile 7 (قَوْمًا صَالِحِيْنَ)
    click_tile(driver, 7)
    time.sleep(0.4)
    info63_7 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 63 Tile 7 (قَوْمًا صَالِحِيْنَ): {info63_7}")
    assert info63_7['isPlaying'] and info63_7['text'] == 'قَوْمًا صَالِحِيْنَ'

    # Click Tile 13 (خَطَأً كَبِيْرًا - in centered last row)
    click_tile(driver, 13)
    time.sleep(0.4)
    info63_13 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 63 Tile 13 (خَطَأً كَبِيْرًا): {info63_13}")
    assert info63_13['isPlaying'] and info63_13['text'] == 'خَطَأً كَبِيْرًا'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)

    # Click Tile 13 in Rawaan
    click_tile(driver, 13)
    time.sleep(0.4)
    info63_13_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 63 Tile 13 (خَطَأً كَبِيْرًا - rawan): {info63_13_r}")
    assert info63_13_r['isPlaying'] and info63_13_r['text'] == 'خَطَأً كَبِيْرًا'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL LOCALHOST INTERACTIVE TESTS FOR TAKHTI 12 PASSED SUCCESSFULLY! <<<")

finally:
    driver.quit()
