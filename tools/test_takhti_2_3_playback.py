import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import sys

sys.stdout.reconfigure(encoding='utf-8')

options = Options()
options.add_argument('--headless=new')
options.add_argument('--autoplay-policy=no-user-gesture-required')
options.add_argument('--window-size=1920,1080')

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Takhti 2 & 3 Playback on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)
    
    # 1. Test Screen 10 (Murakkabaat)
    driver.execute_script("window.QaidaApp.openScreen(10);")
    time.sleep(0.5)
    tiles10 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 10 tiles: {len(tiles10)}")
    assert len(tiles10) == 32, f"Expected 32 tiles on Screen 10, got {len(tiles10)}"
    
    # Click tile 0 (تف)
    tiles10[0].click()
    time.sleep(0.4)
    st = driver.execute_script("return {isPlaying: QaidaPlayer.isPlaying(), track: QaidaPlayer.currentTrack, idx: QaidaPlayer.currentIndex};")
    print(f"Clicked Screen 10 Tile 0 (تف): {st}")
    assert st['isPlaying'], "Audio should be playing for Screen 10 Tile 0"
    assert st['track'] == '2-3', f"Expected track 2-3, got {st['track']}"
    assert st['idx'] == 0, f"Expected index 0, got {st['idx']}"
    time.sleep(0.8)

    # 2. Test Screen 11 (Hamza shaklen & words)
    driver.execute_script("window.QaidaApp.openScreen(11);")
    time.sleep(0.5)
    tiles11 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 11 tiles: {len(tiles11)}")
    assert len(tiles11) == 11, f"Expected 11 tiles on Screen 11, got {len(tiles11)}"
    
    # Click Hamza shape 0 (ء) -> global index 32
    tiles11[0].click()
    time.sleep(0.4)
    st = driver.execute_script("return {isPlaying: QaidaPlayer.isPlaying(), track: QaidaPlayer.currentTrack, idx: QaidaPlayer.currentIndex};")
    print(f"Clicked Hamza shape 'ء': {st}")
    assert st['isPlaying'], "Audio should be playing for Hamza shape"
    assert st['idx'] == 32, f"Expected global index 32, got {st['idx']}"
    time.sleep(0.8)

    # 3. Test Screen 14 (Takhti 3 Zabar letters)
    sid = driver.execute_script("return window.SCREENS.findIndex(function(s){ return s.audio && (s.audio.track === '3-1' || s.audio.hijje === '3-1'); });")
    print(f"Screen with track 3-1: index {sid}")
    driver.execute_script(f"window.QaidaApp.openScreen({sid});")
    time.sleep(0.5)
    tiles3 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Takhti 3 tiles: {len(tiles3)}")
    
    # Click tile 0 (اَ)
    tiles3[0].click()
    time.sleep(0.4)
    st = driver.execute_script("return {isPlaying: QaidaPlayer.isPlaying(), mode: currentMode, track: QaidaPlayer.currentTrack, idx: QaidaPlayer.currentIndex};")
    print(f"Clicked Takhti 3 Tile 0 (اَ): {st}")
    assert st['isPlaying'], "Audio should be playing for tile 0 on Takhti 3"
    assert st['idx'] == 0, f"Expected index 0, got {st['idx']}"

    # Click tile 1 (بَ)
    tiles3[1].click()
    time.sleep(0.4)
    st = driver.execute_script("return {isPlaying: QaidaPlayer.isPlaying(), mode: currentMode, track: QaidaPlayer.currentTrack, idx: QaidaPlayer.currentIndex};")
    print(f"Clicked Takhti 3 Tile 1 (بَ): {st}")
    assert st['isPlaying'], "Audio should be playing for tile 1 on Takhti 3"
    assert st['idx'] == 1, f"Expected index 1, got {st['idx']}"

    print("\nALL TAKHTI 2 & 3 INTERACTIVE PLAYBACK TESTS PASSED 100%!")

finally:
    driver.quit()
