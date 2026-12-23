from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1920,1080')
driver = webdriver.Chrome(options=opts)

try:
    print("Testing main app /web/ ...")
    driver.get('http://localhost:8000/web/')
    time.sleep(1)

    # Open screen 2 (Sabaq 1/2) or screen 1
    driver.execute_script("window.QaidaApp.openScreen(2);")
    time.sleep(1)

    logs = driver.get_log('browser')
    print("Logs after opening screen 2:", logs)

    # Find tiles
    tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Found {len(tiles)} tiles on screen 2")
    if tiles:
        print("Clicking first tile:", tiles[0].text)
        tiles[0].click()
        time.sleep(0.5)

        # Check player audio
        p_state = driver.execute_script("""
            const a = window.QaidaApp.player.audio;
            return {
                src: a ? a.src : null,
                currentSrc: a ? a.currentSrc : null,
                currentTime: a ? a.currentTime : null,
                paused: a ? a.paused : null,
                readyState: a ? a.readyState : null,
                networkState: a ? a.networkState : null,
                error: a && a.error ? a.error.message : null
            };
        """)
        print("Player audio state on /web/:", p_state)

        # Also check rule button
        rule_btn = driver.find_element(By.ID, 'btnRule')
        print("btnRule text:", rule_btn.text, "visible:", rule_btn.is_displayed())
        rule_btn.click()
        time.sleep(0.5)

        r_state = driver.execute_script("""
            const a = window.QaidaApp.player.audio;
            return {
                src: a ? a.src : null,
                currentTime: a ? a.currentTime : null,
                paused: a ? a.paused : null,
                error: a && a.error ? a.error.message : null
            };
        """)
        print("Rule audio state on /web/:", r_state)

    driver.save_screenshot('test_web_audio_play.png')

finally:
    driver.quit()
