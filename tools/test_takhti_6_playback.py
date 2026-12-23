import time
import sys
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
    print("=== Testing Takhti 6 (Huroof-e-Leen) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # 1. Screen 38 (Waw-e-Leen Takhti: 6-1 / 6-2, 28 items)
    print("\n--- Testing Screen 38 (Waw-e-Leen Takhti) ---")
    driver.execute_script("window.QaidaApp.openScreen(38);")
    time.sleep(0.5)
    tiles38 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 38 tiles count: {len(tiles38)}")
    assert len(tiles38) == 28, f"Expected 28 tiles on Screen 38, got {len(tiles38)}"

    # Test Rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 38 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (اَوْ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 38 Tile 0 (اَوْ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'اَوْ'

    # Click Tile 27 (يَوْ)
    click_tile(driver, 27)
    time.sleep(0.4)
    info27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 38 Tile 27 (يَوْ): {info27}")
    assert info27['isPlaying'] and info27['text'] == 'يَوْ'

    # 2. Screen 39 (Waw-e-Leen Misaalen: 6-3 / 6-4, 21 items + 12 Imtihaan mute tiles = 33 tiles)
    print("\n--- Testing Screen 39 (Waw-e-Leen Misaalen) ---")
    driver.execute_script("window.QaidaApp.openScreen(39);")
    time.sleep(0.5)
    tiles39 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 39 tiles count: {len(tiles39)}")
    assert len(tiles39) == 33, f"Expected 33 tiles (21 audio + 12 imtihaan) on Screen 39, got {len(tiles39)}"

    # Tile 0 (سَوْفَ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info39_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 39 Tile 0 (سَوْفَ): {info39_0}")
    assert info39_0['isPlaying'] and info39_0['text'] == 'سَوْفَ'

    # Tile 20 (كَوْثَرَ)
    click_tile(driver, 20)
    time.sleep(0.4)
    info39_20 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 39 Tile 20 (كَوْثَرَ): {info39_20}")
    assert info39_20['isPlaying'] and info39_20['text'] == 'كَوْثَرَ'

    # 3. Screen 40 (Ya-e-Leen Takhti: 6-5 / 6-6, 28 items)
    print("\n--- Testing Screen 40 (Ya-e-Leen Takhti) ---")
    driver.execute_script("window.QaidaApp.openScreen(40);")
    time.sleep(0.5)
    tiles40 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 40 tiles count: {len(tiles40)}")
    assert len(tiles40) == 28, f"Expected 28 tiles on Screen 40, got {len(tiles40)}"

    # Tile 0 (اَيْ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info40_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 40 Tile 0 (اَيْ): {info40_0}")
    assert info40_0['isPlaying'] and info40_0['text'] == 'اَيْ'

    # Tile 27 (يَيْ)
    click_tile(driver, 27)
    time.sleep(0.4)
    info40_27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 40 Tile 27 (يَيْ): {info40_27}")
    assert info40_27['isPlaying'] and info40_27['text'] == 'يَيْ'

    # 4. Screen 41 (Ya-e-Leen Misaalen: 6-7 / 6-8, 20 items + 12 Imtihaan mute tiles = 32 tiles)
    print("\n--- Testing Screen 41 (Ya-e-Leen Misaalen) ---")
    driver.execute_script("window.QaidaApp.openScreen(41);")
    time.sleep(0.5)
    tiles41 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 41 tiles count: {len(tiles41)}")
    assert len(tiles41) == 32, f"Expected 32 tiles (20 audio + 12 imtihaan) on Screen 41, got {len(tiles41)}"

    # Tile 0 (غَيْرِ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info41_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 41 Tile 0 (غَيْرِ): {info41_0}")
    assert info41_0['isPlaying'] and info41_0['text'] == 'غَيْرِ'

    # Tile 19 (اَبَوَيْهِ)
    click_tile(driver, 19)
    time.sleep(0.4)
    info41_19 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 41 Tile 19 (اَبَوَيْهِ): {info41_19}")
    assert info41_19['isPlaying'] and info41_19['text'] == 'اَبَوَيْهِ'

    print("\n>>> ALL TAKHTI 6 PLAYBACK TESTS PASSED 100%! <<<")

finally:
    driver.quit()
