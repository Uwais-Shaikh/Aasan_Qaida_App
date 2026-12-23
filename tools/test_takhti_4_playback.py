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

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Takhti 4 (Huroof-e-Maddah) Interactive Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # 1. Test Screen 22 (Alif Maddah Takhti: 4-1 / 4-2, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(22);")
    time.sleep(0.5)
    tiles22 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 22 tiles: {len(tiles22)}")
    assert len(tiles22) == 28, f"Expected 28 tiles on Screen 22, got {len(tiles22)}"

    # Click Rule button
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Rule on Screen 22 playing: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule audio should be playing"
        # Stop rule
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (ءَا)
    tiles22[0].click()
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null,
            rawan: p ? p.getAttribute('data-audio-rawan') : null,
            hijje: p ? p.getAttribute('data-audio-hijje') : null
        };
    """)
    print(f"Clicked Screen 22 Tile 0: {info0}")
    assert info0['isPlaying'], "Audio should be playing for Tile 0"
    assert info0['text'] == 'ءَا', f"Expected ءَا, got {info0['text']}"

    # Click Tile 27 (يَا)
    tiles22[27].click()
    time.sleep(0.4)
    info27 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null,
            rawan: p ? p.getAttribute('data-audio-rawan') : null
        };
    """)
    print(f"Clicked Screen 22 Tile 27: {info27}")
    assert info27['isPlaying'], "Audio should be playing for Tile 27"
    assert info27['text'] == 'يَا', f"Expected يَا, got {info27['text']}"

    # 2. Test Screen 23 (Alif Maddah Misaalen: 4-3 / 4-4, 34 words)
    driver.execute_script("window.QaidaApp.openScreen(23);")
    time.sleep(0.5)
    tiles23 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 23 tiles: {len(tiles23)}")
    assert len(tiles23) == 34, f"Expected 34 tiles on Screen 23, got {len(tiles23)}"

    tiles23[0].click()
    time.sleep(0.4)
    info23_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 23 Tile 0 (اِذَا): {info23_0}")
    assert info23_0['isPlaying'] and info23_0['text'] == 'اِذَا'

    tiles23[33].click()
    time.sleep(0.4)
    info23_33 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 23 Tile 33 (شَانِئَكَ): {info23_33}")
    assert info23_33['isPlaying'] and info23_33['text'] == 'شَانِئَكَ'

    # 3. Test Screen 25 (Waw Maddah Takhti: 4-5 / 4-6, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(25);")
    time.sleep(0.5)
    tiles25 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 25 tiles: {len(tiles25)}")
    assert len(tiles25) == 28, f"Expected 28 tiles on Screen 25, got {len(tiles25)}"

    tiles25[0].click()
    time.sleep(0.4)
    info25_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 25 Tile 0 (اُوْ): {info25_0}")
    assert info25_0['isPlaying'] and info25_0['text'] == 'اُوْ'

    # 4. Test Screen 28 (Ya Maddah Takhti: 4-9 / 4-10, 28 letters)
    driver.execute_script("window.QaidaApp.openScreen(28);")
    time.sleep(0.5)
    tiles28 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 28 tiles: {len(tiles28)}")
    assert len(tiles28) == 28, f"Expected 28 tiles on Screen 28, got {len(tiles28)}"

    tiles28[0].click()
    time.sleep(0.4)
    info28_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 28 Tile 0 (اِيْ): {info28_0}")
    assert info28_0['isPlaying'] and info28_0['text'] == 'اِيْ'

    # 5. Test Screen 31 (Huroof-e-Maddah Mashq: 4-13 / 4-14, 23 audio words + 12 Imtihaan mute tiles)
    driver.execute_script("window.QaidaApp.openScreen(31);")
    time.sleep(0.5)
    tiles31 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"\nScreen 31 tiles: {len(tiles31)}")
    assert len(tiles31) == 35, f"Expected 35 tiles on Screen 31, got {len(tiles31)}"

    tiles31[0].click()
    time.sleep(0.4)
    info31_0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 31 Tile 0 (لِحَيَاتِيْ): {info31_0}")
    assert info31_0['isPlaying'] and info31_0['text'] == 'لِحَيَاتِيْ'

    tiles31[22].click()
    time.sleep(0.4)
    info31_22 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return {
            isPlaying: QaidaPlayer.isPlaying(),
            text: p ? p.getAttribute('data-t') : null
        };
    """)
    print(f"Clicked Screen 31 Tile 22 (لِيَكُوْنُوْا): {info31_22}")
    assert info31_22['isPlaying'] and info31_22['text'] == 'لِيَكُوْنُوْا'

    print("\n>>> ALL TAKHTI 4 PLAYBACK TESTS PASSED 100%! <<<")

finally:
    driver.quit()
