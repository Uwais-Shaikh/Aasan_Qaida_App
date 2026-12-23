from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1920,1080')
opts.add_argument('--autoplay-policy=no-user-gesture-required')
driver = webdriver.Chrome(options=opts)

try:
    print("Testing Screen 10...")
    driver.get('http://localhost:8000/web/')
    time.sleep(1)

    driver.execute_script("window.QaidaApp.openScreen(10);")
    time.sleep(0.5)

    tiles10 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 10 tiles: {len(tiles10)}")
    assert len(tiles10) == 32, f"Expected 32, got {len(tiles10)}"

    # Click first tile
    print("Clicking Screen 10 tile 0:", tiles10[0].text)
    tiles10[0].click()
    time.sleep(0.3)
    p1 = driver.execute_script("return window.QaidaPlayer.isPlaying();")
    print("Is playing:", p1)
    assert p1, "Playback failed on Screen 10"

    print("\nTesting Screen 11...")
    driver.execute_script("window.QaidaApp.openScreen(11);")
    time.sleep(0.5)

    tiles11 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 11 tiles: {len(tiles11)}")
    assert len(tiles11) == 11, f"Expected 11, got {len(tiles11)}"

    # Click first tile 'ء'
    print("Clicking Screen 11 tile 0 (Hamza apni shakl):", tiles11[0].text)
    tiles11[0].click()
    time.sleep(0.3)
    p2 = driver.execute_script("return window.QaidaPlayer.isPlaying();")
    print("Is playing:", p2)
    assert p2, "Playback failed on Screen 11"

    # Click a word tile 'أذن'
    print("Clicking Screen 11 tile 4 (أذن):", tiles11[4].text)
    tiles11[4].click()
    time.sleep(0.3)
    p3 = driver.execute_script("return window.QaidaPlayer.isPlaying();")
    print("Is playing:", p3)
    assert p3, "Playback failed on Screen 11 word tile"

    print("\nALL SCREEN 10 AND 11 TESTS PASSED!")

finally:
    driver.quit()
