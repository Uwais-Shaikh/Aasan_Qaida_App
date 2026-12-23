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
    print("=== Testing Takhti 7 (Tanween) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # 1. Screen 43 (Do Zabar Takhti: 7-1 / 7-2, 28 letters)
    print("\n--- Testing Screen 43 (Do Zabar Takhti) ---")
    driver.execute_script("window.QaidaApp.openScreen(43);")
    time.sleep(0.5)
    tiles43 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 43 tiles: {len(tiles43)}")
    assert len(tiles43) == 28, f"Expected 28 tiles on Screen 43, got {len(tiles43)}"

    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 43 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 43 Tile 0 (اً): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'اً'

    click_tile(driver, 27)
    time.sleep(0.4)
    info27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 43 Tile 27 (يًا): {info27}")
    assert info27['isPlaying'] and info27['text'] == 'يًا'

    # 2. Screen 44 (Do Zabar Misaalen: 7-3 / 7-4, 33 audio + 12 mute imtihaan = 45 tiles)
    print("\n--- Testing Screen 44 (Do Zabar Misaalen) ---")
    driver.execute_script("window.QaidaApp.openScreen(44);")
    time.sleep(0.5)
    tiles44 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 44 tiles: {len(tiles44)}")
    assert len(tiles44) == 45, f"Expected 45 tiles on Screen 44, got {len(tiles44)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info44_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 44 Tile 0 (اِذًا): {info44_0}")
    assert info44_0['isPlaying'] and info44_0['text'] == 'اِذًا'

    click_tile(driver, 32)
    time.sleep(0.4)
    info44_32 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 44 Tile 32 (جَسَدًا): {info44_32}")
    assert info44_32['isPlaying'] and info44_32['text'] == 'جَسَدًا'

    # 3. Screen 45 (Do Zer Takhti: 7-5 / 7-6, 28 letters)
    print("\n--- Testing Screen 45 (Do Zer Takhti) ---")
    driver.execute_script("window.QaidaApp.openScreen(45);")
    time.sleep(0.5)
    tiles45 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 45 tiles: {len(tiles45)}")
    assert len(tiles45) == 28, f"Expected 28 tiles on Screen 45, got {len(tiles45)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info45_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 45 Tile 0 (اٍ): {info45_0}")
    assert info45_0['isPlaying'] and info45_0['text'] == 'اٍ'

    click_tile(driver, 27)
    time.sleep(0.4)
    info45_27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 45 Tile 27 (يٍ): {info45_27}")
    assert info45_27['isPlaying'] and info45_27['text'] == 'يٍ'

    # 4. Screen 46 (Do Zer Misaalen: 7-7 / 7-8, 26 audio + 12 mute imtihaan = 38 tiles)
    print("\n--- Testing Screen 46 (Do Zer Misaalen) ---")
    driver.execute_script("window.QaidaApp.openScreen(46);")
    time.sleep(0.5)
    tiles46 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 46 tiles: {len(tiles46)}")
    assert len(tiles46) == 38, f"Expected 38 tiles on Screen 46, got {len(tiles46)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info46_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 46 Tile 0 (عَدَدٍ): {info46_0}")
    assert info46_0['isPlaying'] and info46_0['text'] == 'عَدَدٍ'

    click_tile(driver, 25)
    time.sleep(0.4)
    info46_25 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 46 Tile 25 (بِغَضَبٍ): {info46_25}")
    assert info46_25['isPlaying'] and info46_25['text'] == 'بِغَضَبٍ'

    # 5. Screen 47 (Do Pesh Takhti + Misaalen Part 1: 36 tiles)
    print("\n--- Testing Screen 47 (Do Pesh Takhti + Misaalen Part 1) ---")
    driver.execute_script("window.QaidaApp.openScreen(47);")
    time.sleep(0.5)
    tiles47 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 47 tiles: {len(tiles47)}")
    assert len(tiles47) == 36, f"Expected 36 tiles on Screen 47, got {len(tiles47)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info47_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 47 Tile 0 (اٌ): {info47_0}")
    assert info47_0['isPlaying'] and info47_0['text'] == 'اٌ'

    click_tile(driver, 27)
    time.sleep(0.4)
    info47_27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 47 Tile 27 (يٌ): {info47_27}")
    assert info47_27['isPlaying'] and info47_27['text'] == 'يٌ'

    click_tile(driver, 28)
    time.sleep(0.4)
    info47_28 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 47 Tile 28 (اَبٌ): {info47_28}")
    assert info47_28['isPlaying'] and info47_28['text'] == 'اَبٌ'

    click_tile(driver, 35)
    time.sleep(0.4)
    info47_35 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 47 Tile 35 (رَحِمٌ): {info47_35}")
    assert info47_35['isPlaying'] and info47_35['text'] == 'رَحِمٌ'

    # 6. Screen 48 (Do Pesh Misaalen Part 2: 27 audio + 12 mute imtihaan = 39 tiles)
    print("\n--- Testing Screen 48 (Do Pesh Misaalen Part 2) ---")
    driver.execute_script("window.QaidaApp.openScreen(48);")
    time.sleep(0.5)
    tiles48 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 48 tiles: {len(tiles48)}")
    assert len(tiles48) == 39, f"Expected 39 tiles on Screen 48, got {len(tiles48)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info48_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 48 Tile 0 (عَشْرٌ): {info48_0}")
    assert info48_0['isPlaying'] and info48_0['text'] == 'عَشْرٌ'

    click_tile(driver, 26)
    time.sleep(0.4)
    info48_26 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Screen 48 Tile 26 (لُبَدٌ): {info48_26}")
    assert info48_26['isPlaying'] and info48_26['text'] == 'لُبَدٌ'

    print("\n>>> ALL TAKHTI 7 PLAYBACK TESTS PASSED 100%! <<<")

finally:
    driver.quit()
