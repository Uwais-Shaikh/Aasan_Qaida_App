"""Selenium automated playback and centering test for Takhti 13 (Screens 64, 65).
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
    print("=== Testing Takhti 13 Interactive Playback and Layout on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # =========================================================================
    # Screen 64 (Page 56: Idghaam Ma'al Gunnah)
    # 8 audio tiles + 4 mute mashq tiles = 12 tiles total
    # =========================================================================
    print("\n--- Testing Screen 64 (Page 56: Idghaam Ma'al Gunnah) ---")
    driver.execute_script("window.QaidaApp.openScreen(64);")
    time.sleep(0.5)

    tiles64 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 64 total tiles: {len(tiles64)}")
    assert len(tiles64) == 12, f"Expected 12 tiles on Screen 64, got {len(tiles64)}"

    # Check centered layout on the 3rd grid (the 2 items row for audio tiles)
    third_grid_justify64 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        return grids[2] ? window.getComputedStyle(grids[2]).justifyContent : null;
    """)
    print(f"Screen 64 3rd grid (2-item row) justify-content: {third_grid_justify64}")
    assert third_grid_justify64 == 'center', f"Expected center justify-content, got {third_grid_justify64}"

    # Test Rule Playback
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 64 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (مِنْ مُّدَّكِرٍ) in Hijje
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 64 Tile 0 (مِنْ مُّدَّكِرٍ - hijje): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'مِنْ مُّدَّكِرٍ'

    # Click Tile 3 (مِنْ مَّسَدٍ)
    click_tile(driver, 3)
    time.sleep(0.4)
    info3 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 64 Tile 3 (مِنْ مَّسَدٍ): {info3}")
    assert info3['isPlaying'] and info3['text'] == 'مِنْ مَّسَدٍ'

    # Click Tile 7 (لَنْ يَّقْدِرَ - centered row)
    click_tile(driver, 7)
    time.sleep(0.4)
    info7 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 64 Tile 7 (لَنْ يَّقْدِرَ): {info7}")
    assert info7['isPlaying'] and info7['text'] == 'لَنْ يَّقْدِرَ'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)
    curr_mode = driver.execute_script("return QaidaApp.getCurrentMode ? QaidaApp.getCurrentMode() : 'rawan';")
    print(f"Screen 64 Mode switched to: {curr_mode}")

    # Click Tile 0 in Rawaan
    click_tile(driver, 0)
    time.sleep(0.4)
    info0_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 64 Tile 0 (مِنْ مُّدَّكِرٍ - rawan): {info0_r}")
    assert info0_r['isPlaying'] and info0_r['text'] == 'مِنْ مُّدَّكِرٍ'

    # Click Tile 7 in Rawaan
    click_tile(driver, 7)
    time.sleep(0.4)
    info7_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 64 Tile 7 (لَنْ يَّقْدِرَ - rawan): {info7_r}")
    assert info7_r['isPlaying'] and info7_r['text'] == 'لَنْ يَّقْدِرَ'
    driver.execute_script("QaidaPlayer.stop();")

    # =========================================================================
    # Screen 65 (Page 57: Idghaam bilaa Gunnah)
    # 9 audio tiles + 3 mute mashq tiles = 12 tiles total
    # =========================================================================
    print("\n--- Testing Screen 65 (Page 57: Idghaam bilaa Gunnah) ---")
    driver.execute_script("window.QaidaApp.openScreen(65);")
    time.sleep(0.5)

    tiles65 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 65 total tiles: {len(tiles65)}")
    assert len(tiles65) == 12, f"Expected 12 tiles on Screen 65, got {len(tiles65)}"

    # Switch back to Hijje first
    driver.find_element(By.ID, 'btnModeHijje').click()
    time.sleep(0.3)

    # Test Rule Playback
    btn_rule65 = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule65:
        btn_rule65[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 65 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (اِلَّا مَنْ رَّحِمَ) in Hijje
    click_tile(driver, 0)
    time.sleep(0.4)
    s65_info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 65 Tile 0 (اِلَّا مَنْ رَّحِمَ - hijje): {s65_info0}")
    assert s65_info0['isPlaying'] and s65_info0['text'] == 'اِلَّا مَنْ رَّحِمَ'

    # Click Tile 4 (يَكُنْ لَّهٗ)
    click_tile(driver, 4)
    time.sleep(0.4)
    s65_info4 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 65 Tile 4 (يَكُنْ لَّهٗ): {s65_info4}")
    assert s65_info4['isPlaying'] and s65_info4['text'] == 'يَكُنْ لَّهٗ'

    # Click Tile 8 (هُمَزَةٍ لُّمَزَةٍ)
    click_tile(driver, 8)
    time.sleep(0.4)
    s65_info8 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 65 Tile 8 (هُمَزَةٍ لُّمَزَةٍ): {s65_info8}")
    assert s65_info8['isPlaying'] and s65_info8['text'] == 'هُمَزَةٍ لُّمَزَةٍ'
    driver.execute_script("QaidaPlayer.stop();")

    # Switch Mode to Rawaan
    driver.find_element(By.ID, 'btnModeRawan').click()
    time.sleep(0.3)

    # Click Tile 0 in Rawaan
    click_tile(driver, 0)
    time.sleep(0.4)
    s65_info0_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 65 Tile 0 (اِلَّا مَنْ رَّحِمَ - rawan): {s65_info0_r}")
    assert s65_info0_r['isPlaying'] and s65_info0_r['text'] == 'اِلَّا مَنْ رَّحِمَ'

    # Click Tile 8 in Rawaan
    click_tile(driver, 8)
    time.sleep(0.4)
    s65_info8_r = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 65 Tile 8 (هُمَزَةٍ لُّمَزَةٍ - rawan): {s65_info8_r}")
    assert s65_info8_r['isPlaying'] and s65_info8_r['text'] == 'هُمَزَةٍ لُّمَزَةٍ'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL TAKHTI 13 PLAYBACK AND LAYOUT TESTS PASSED 100%! <<<")

finally:
    driver.quit()
