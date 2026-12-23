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
driver = webdriver.Chrome(options=opts)

try:
    driver.get('http://localhost:8000/tools/marker.html')
    time.sleep(1)

    sel = Select(driver.find_element(By.ID, 'selTrack'))
    sel.select_by_value('1-2')
    time.sleep(1)

    # Re-query elements
    rows = driver.find_elements(By.CSS_SELECTOR, '#itemsList .item-row')
    rows[1].click() # Item 0
    time.sleep(0.5)

    # Click Play Item button
    btn = driver.find_element(By.ID, 'btnPlayItem')
    btn.click()
    time.sleep(0.2)

    res = driver.execute_script("""
        const audio = document.getElementById('audioEl');
        return {
            currentTime: audio.currentTime,
            paused: audio.paused,
            seeking: audio.seeking,
            btnPlayText: document.getElementById('btnPlayPause').textContent
        };
    """)
    print("State 200ms after clicking Play Item:", res)
    
    time.sleep(1)
    res2 = driver.execute_script("""
        const audio = document.getElementById('audioEl');
        return {
            currentTime: audio.currentTime,
            paused: audio.paused,
            btnPlayText: document.getElementById('btnPlayPause').textContent
        };
    """)
    print("State 1200ms after clicking Play Item:", res2)

    # Now test Play/Pause (Space) button
    btn_play = driver.find_element(By.ID, 'btnPlayPause')
    btn_play.click()
    time.sleep(0.5)
    res3 = driver.execute_script("""
        const audio = document.getElementById('audioEl');
        return {
            currentTime: audio.currentTime,
            paused: audio.paused,
            btnPlayText: document.getElementById('btnPlayPause').textContent
        };
    """)
    print("State after clicking Play/Pause (Space):", res3)

finally:
    driver.quit()
