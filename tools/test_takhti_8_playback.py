"""Selenium automated playback test for Takhti 8 (Sukoon / Jazm: Screens 49, 50, 51, 52).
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
    print("=== Testing Takhti 8 (Sukoon / Jazm) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # 1. Screen 49 (Sabaq 8/1 & 8/2 - Page 44: 28 tiles)
    print("\n--- Testing Screen 49 (Page 44: Sukoon ki Takhti & Jazm ki Misaalen part 1) ---")
    driver.execute_script("window.QaidaApp.openScreen(49);")
    time.sleep(0.5)

    tiles49 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 49 tiles: {len(tiles49)}")
    assert len(tiles49) == 28, f"Expected 28 tiles on Screen 49, got {len(tiles49)}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 49 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (قُلْ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info49_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 49 Tile 0 (قُلْ): {info49_0}")
    assert info49_0['isPlaying'] and info49_0['text'] == 'قُلْ'

    # Click Tile 19 (كُنْ)
    click_tile(driver, 19)
    time.sleep(0.4)
    info49_19 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 49 Tile 19 (كُنْ): {info49_19}")
    assert info49_19['isPlaying'] and info49_19['text'] == 'كُنْ'

    # Click Tile 20 (عَنْهُ)
    click_tile(driver, 20)
    time.sleep(0.4)
    info49_20 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 49 Tile 20 (عَنْهُ): {info49_20}")
    assert info49_20['isPlaying'] and info49_20['text'] == 'عَنْهُ'

    # Click Tile 27 (عِهْنٍ)
    click_tile(driver, 27)
    time.sleep(0.4)
    info49_27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 49 Tile 27 (عِهْنٍ): {info49_27}")
    assert info49_27['isPlaying'] and info49_27['text'] == 'عِهْنٍ'
    driver.execute_script("QaidaPlayer.stop();")

    # 2. Screen 50 (Sabaq 8/3 & 8/4 - Page 45: 42 tiles)
    print("\n--- Testing Screen 50 (Page 45: Jazm ki Misaalen part 2 & Mazeed Misaalen part 1) ---")
    driver.execute_script("window.QaidaApp.openScreen(50);")
    time.sleep(0.5)

    tiles50 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 50 tiles: {len(tiles50)}")
    assert len(tiles50) == 42, f"Expected 42 tiles on Screen 50, got {len(tiles50)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info50_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 50 Tile 0 (اَسْرِ): {info50_0}")
    assert info50_0['isPlaying'] and info50_0['text'] == 'اَسْرِ'

    click_tile(driver, 21)
    time.sleep(0.4)
    info50_21 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 50 Tile 21 (ذِكْرُ): {info50_21}")
    assert info50_21['isPlaying'] and info50_21['text'] == 'ذِكْرُ'

    click_tile(driver, 22)
    time.sleep(0.4)
    info50_22 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 50 Tile 22 (يَفْعَلُ): {info50_22}")
    assert info50_22['isPlaying'] and info50_22['text'] == 'يَفْعَلُ'

    click_tile(driver, 41)
    time.sleep(0.4)
    info50_41 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 50 Tile 41 (بِحَمْدِ): {info50_41}")
    assert info50_41['isPlaying'] and info50_41['text'] == 'بِحَمْدِ'
    driver.execute_script("QaidaPlayer.stop();")

    # 3. Screen 51 (Sabaq 8/5 & 8/6 - Page 46 Part 1: 15 tiles)
    print("\n--- Testing Screen 51 (Page 46 Part 1: Jazm ki Mazeed Misaalen part 2) ---")
    driver.execute_script("window.QaidaApp.openScreen(51);")
    time.sleep(0.5)

    tiles51 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 51 tiles: {len(tiles51)}")
    assert len(tiles51) == 15, f"Expected 15 tiles on Screen 51, got {len(tiles51)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info51_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 51 Tile 0 (لَبِسْتَ): {info51_0}")
    assert info51_0['isPlaying'] and info51_0['text'] == 'لَبِسْتَ'

    click_tile(driver, 14)
    time.sleep(0.4)
    info51_14 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 51 Tile 14 (فَتَبْهَتُهُمْ): {info51_14}")
    assert info51_14['isPlaying'] and info51_14['text'] == 'فَتَبْهَتُهُمْ'
    driver.execute_script("QaidaPlayer.stop();")

    # 4. Screen 52 (Sabaq 8/7 & 8/8 - Page 46 Part 2: Hamzah Saakinah, 24 tiles)
    print("\n--- Testing Screen 52 (Page 46 Part 2: Hamzah Saakinah) ---")
    driver.execute_script("window.QaidaApp.openScreen(52);")
    time.sleep(0.5)

    tiles52 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 52 tiles: {len(tiles52)}")
    assert len(tiles52) == 24, f"Expected 24 tiles on Screen 52, got {len(tiles52)}"

    btn_rule52 = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule52:
        btn_rule52[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 52 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing on Screen 52"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    click_tile(driver, 0)
    time.sleep(0.4)
    info52_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 52 Tile 0 (مَأْكُوْلٍ): {info52_0}")
    assert info52_0['isPlaying'] and info52_0['text'] == 'مَأْكُوْلٍ'

    click_tile(driver, 11)
    time.sleep(0.4)
    info52_11 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 52 Tile 11 (رَأٰى): {info52_11}")
    assert info52_11['isPlaying'] and info52_11['text'] == 'رَأٰى'

    click_tile(driver, 23)
    time.sleep(0.4)
    info52_23 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 52 Tile 23 (اَخْطَأْنَا): {info52_23}")
    assert info52_23['isPlaying'] and info52_23['text'] == 'اَخْطَأْنَا'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL TAKHTI 8 PLAYBACK TESTS PASSED 100%! <<<")
finally:
    driver.quit()
