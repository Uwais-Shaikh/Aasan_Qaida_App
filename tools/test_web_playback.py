from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1600,900')
opts.add_argument('--autoplay-policy=no-user-gesture-required')
driver = webdriver.Chrome(options=opts)

try:
    print("=== Testing /web/ App Audio Playback ===")
    driver.get('http://localhost:8000/web/')
    time.sleep(1)

    # 1. Open Screen 1 (Sabaq 1/1 Mufradaat)
    cards = driver.find_elements(By.CSS_SELECTOR, '#homeCards .card')
    cards[0].click()
    time.sleep(0.5)

    # Find tiles
    tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Found {len(tiles)} tiles on Screen 1")

    # Expose audio element for test verification
    driver.execute_script("""
        window._getTestAudio = function() {
            // Find HTMLAudioElement by intercepting or checking document audio
            // In player.js, audio is in closure, let's test if QaidaPlayer.isPlaying() works
            return {
                isPlaying: window.QaidaPlayer.isPlaying(),
                isPagePlaying: window.QaidaPlayer.isPagePlaying()
            };
        };
    """)

    # Click first tile 'ا' (Item 0)
    print("Clicking first tile 'ا'...")
    tiles[0].click()
    time.sleep(0.4)

    s1 = driver.execute_script("return window._getTestAudio();")
    print("State 400ms after clicking tile 0:", s1)
    assert s1['isPlaying'], f"Expected isPlaying=True, got {s1}"

    # Wait for tile 0 to finish
    time.sleep(1.5)
    s2 = driver.execute_script("return window._getTestAudio();")
    print("State 1900ms after clicking tile 0:", s2)

    # Click second tile 'ب' (Item 1)
    print("Clicking second tile 'ب'...")
    tiles[1].click()
    time.sleep(0.4)

    s3 = driver.execute_script("return window._getTestAudio();")
    print("State 400ms after clicking tile 1:", s3)
    assert s3['isPlaying'], f"Expected isPlaying=True, got {s3}"

    # Test "Qayda Sunein" (Play Rule)
    btnRule = driver.find_element(By.ID, 'btnPlayRule')
    if btnRule:
        print("Clicking 'Qayda Sunein' button...")
        btnRule.click()
        time.sleep(0.5)
        s_rule = driver.execute_script("return { isPlaying: window.QaidaPlayer.isPlaying(), isRulePlaying: window.QaidaPlayer.isRulePlaying() };")
        print("State during Qayda audio:", s_rule)
        assert s_rule['isRulePlaying'], f"Expected isRulePlaying=True, got {s_rule}"

    print("ALL WEB APP AUDIO PLAYBACK TESTS PASSED!")

finally:
    driver.quit()
