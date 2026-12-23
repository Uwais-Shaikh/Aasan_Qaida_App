import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--autoplay-policy=no-user-gesture-required')
options.add_argument('--window-size=1920,1080')

def click_tile(driver, idx):
    driver.execute_script("var t = document.querySelectorAll('#lessonSheet .tile')[arguments[0]]; if (t) t.click();", idx)

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Takhti 5 (Harakaat-e-Maddah) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # 1. Test Screen 32 (Khada Zabar Takhti: 5-1 / 5-2, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(32);")
    time.sleep(0.5)
    tiles32 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 32 tiles: {len(tiles32)}")
    assert len(tiles32) == 28, f"Expected 28 tiles on Screen 32, got {len(tiles32)}"

    # Click Rule button
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Rule on Screen 32 playing: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule audio should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (اٰ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 32 Tile 0 (اٰ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'اٰ'

    # Click Tile 27 (یٰ)
    click_tile(driver, 27)
    time.sleep(0.4)
    info27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 32 Tile 27 (یٰ): {info27}")
    assert info27['isPlaying'] and info27['text'] == 'یٰ'

    # 2. Test Screen 33 (Khada Zabar Misaalen: 5-3 / 5-4, 16 audio + 18 Imtihaan mute tiles)
    driver.execute_script("window.QaidaApp.openScreen(33);")
    time.sleep(0.5)
    tiles33 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 33 tiles: {len(tiles33)}")
    assert len(tiles33) == 34, f"Expected 34 tiles on Screen 33, got {len(tiles33)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info33_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 33 Tile 0 (هٰذَا): {info33_0}")
    assert info33_0['isPlaying'] and info33_0['text'] == 'هٰذَا'

    click_tile(driver, 15)
    time.sleep(0.4)
    info33_15 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 33 Tile 15 (طَغٰى): {info33_15}")
    assert info33_15['isPlaying'] and info33_15['text'] == 'طَغٰى'

    # 3. Test Screen 34 (Khadi Zer Takhti: 5-5 / 5-6, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(34);")
    time.sleep(0.5)
    tiles34 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 34 tiles: {len(tiles34)}")
    assert len(tiles34) == 28, f"Expected 28 tiles on Screen 34, got {len(tiles34)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info34_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 34 Tile 0 (اٖ): {info34_0}")
    assert info34_0['isPlaying'] and info34_0['text'] == 'اٖ'

    # 4. Test Screen 35 (Khadi Zer Misaalen: 5-7 / 5-8, 17 audio + 11 Imtihaan mute tiles)
    driver.execute_script("window.QaidaApp.openScreen(35);")
    time.sleep(0.5)
    tiles35 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 35 tiles: {len(tiles35)}")
    assert len(tiles35) == 28, f"Expected 28 tiles on Screen 35, got {len(tiles35)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info35_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 35 Tile 0 (بِكِتَابِهٖ): {info35_0}")
    assert info35_0['isPlaying'] and info35_0['text'] == 'بِكِتَابِهٖ'

    # 5. Test Screen 36 (Ulta Pesh Takhti: 5-9 / 5-10, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(36);")
    time.sleep(0.5)
    tiles36 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 36 tiles: {len(tiles36)}")
    assert len(tiles36) == 28, f"Expected 28 tiles on Screen 36, got {len(tiles36)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info36_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 36 Tile 0 (اٗ): {info36_0}")
    assert info36_0['isPlaying'] and info36_0['text'] == 'اٗ'

    # 6. Test Screen 37 (Ulta Pesh Misaalen: 5-11 / 5-12, 19 audio + 12 Imtihaan mute tiles)
    driver.execute_script("window.QaidaApp.openScreen(37);")
    time.sleep(0.5)
    tiles37 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 37 tiles: {len(tiles37)}")
    assert len(tiles37) == 31, f"Expected 31 tiles on Screen 37, got {len(tiles37)}"

    click_tile(driver, 0)
    time.sleep(0.4)
    info37_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 37 Tile 0 (لَهٗ): {info37_0}")
    assert info37_0['isPlaying'] and info37_0['text'] == 'لَهٗ'

    click_tile(driver, 18)
    time.sleep(0.4)
    info37_18 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 37 Tile 18 (مَعَهٗ): {info37_18}")
    assert info37_18['isPlaying'] and info37_18['text'] == 'مَعَهٗ'

    print("\n>>> ALL TAKHTI 5 PLAYBACK TESTS PASSED 100%! <<<")

finally:
    driver.quit()
