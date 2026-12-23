from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1600,900')
# Note: Chrome headless audio policy: disable autoplay policy
opts.add_argument('--autoplay-policy=no-user-gesture-required')
driver = webdriver.Chrome(options=opts)

try:
    print("--- 1. Testing Marker Tool (tools/marker.html) ---")
    driver.get('http://localhost:8000/tools/marker.html')
    time.sleep(1)

    # Check track source
    audio_src = driver.execute_script("return document.getElementById('audioEl').src;")
    print("audio.src:", audio_src)

    # Check readyState and error of audio element
    audio_info = driver.execute_script("""
        const a = document.getElementById('audioEl');
        return {
            src: a.src,
            readyState: a.readyState,
            networkState: a.networkState,
            error: a.error ? {code: a.error.code, message: a.error.message} : null,
            duration: a.duration,
            paused: a.paused
        };
    """)
    print("Marker audio info:", audio_info)

    # Click first item in list
    items = driver.find_elements(By.CSS_SELECTOR, '#itemsList .item-row')
    print(f"Found {len(items)} item rows")
    if items:
        items[1].click() # Click first item (index 1 after rule)
        time.sleep(0.3)
        btnPlayItem = driver.find_element(By.ID, 'btnPlayItem')
        print("Clicking btnPlayItem...")
        btnPlayItem.click()
        time.sleep(0.5)

        play_state = driver.execute_script("""
            const a = document.getElementById('audioEl');
            return {
                currentTime: a.currentTime,
                paused: a.paused,
                duration: a.duration,
                error: a.error ? {code: a.error.code, message: a.error.message} : null
            };
        """)
        print("Play state after clicking btnPlayItem:", play_state)

    print("\n--- 2. Testing Web App (/web/) ---")
    driver.get('http://localhost:8000/web/')
    time.sleep(1)

    # Click first card on home screen (Sabaq 1)
    cards = driver.find_elements(By.CSS_SELECTOR, '#homeCards .card')
    print(f"Found {len(cards)} home cards")
    if cards:
        print("Clicking first home card...")
        cards[0].click()
        time.sleep(0.5)

        # We are on Sabaq 1/1
        tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
        print(f"Found {len(tiles)} tiles on screen 1")
        if tiles:
            print(f"Clicking first tile ({tiles[0].text})...")
            tiles[0].click()
            time.sleep(0.5)

            web_audio_state = driver.execute_script("""
                return {
                    isPlaying: window.QaidaPlayer.isPlaying(),
                    isPagePlaying: window.QaidaPlayer.isPagePlaying(),
                    hasAudio: window.QaidaPlayer.hasAudio(window.pagePlayableItems ? window.pagePlayableItems[0] : null)
                };
            """)
            print("Web audio state after clicking tile:", web_audio_state)

    # Check browser console errors for both pages
    logs = driver.get_log('browser')
    print("\nBrowser console logs:")
    for log in logs:
        print(" ", log['level'], log['message'])

finally:
    driver.quit()
