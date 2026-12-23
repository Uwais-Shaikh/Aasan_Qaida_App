"""Test marker.html playback of item 9 on Sabaq 1-1 or 3-5 via DOM.
"""
import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--autoplay-policy=no-user-gesture-required')
options.add_argument('--window-size=1920,1080')

driver = webdriver.Chrome(options=options)
try:
    print("Loading marker.html...")
    driver.get("http://localhost:8000/tools/marker.html")
    time.sleep(2.0)

    # Check DOM state
    info = driver.execute_script("""
        var sel = document.getElementById('selTrack');
        var audio = document.getElementById('audioEl');
        var statTime = document.getElementById('statTime');
        var statDur = document.getElementById('statDur');
        var badgeSource = document.getElementById('badgeSource');
        return {
            trackValue: sel.value,
            audioSrc: audio.src,
            audioDur: audio.duration,
            statTime: statTime ? statTime.textContent : null,
            statDur: statDur ? statDur.textContent : null,
            badgeSource: badgeSource ? badgeSource.textContent : null
        };
    """)
    print("Initial DOM state:", info)

    # Switch track to 3-5
    driver.execute_script("""
        var sel = document.getElementById('selTrack');
        sel.value = '3-5';
        sel.dispatchEvent(new Event('change'));
    """)
    time.sleep(1.5)

    info35 = driver.execute_script("""
        var sel = document.getElementById('selTrack');
        var audio = document.getElementById('audioEl');
        var statTime = document.getElementById('statTime');
        var statDur = document.getElementById('statDur');
        var badgeSource = document.getElementById('badgeSource');
        var rows = document.querySelectorAll('.item-row');
        return {
            trackValue: sel.value,
            audioSrc: audio.src,
            audioDur: audio.duration,
            statTime: statTime ? statTime.textContent : null,
            statDur: statDur ? statDur.textContent : null,
            badgeSource: badgeSource ? badgeSource.textContent : null,
            rowsCount: rows.length,
            row9Text: rows[10] ? rows[10].textContent.trim().replace(/\\s+/g, ' ') : null
        };
    """)
    print("After switch to 3-5:", info35)

    # Now click item 9 row and see what happens to audio.currentTime
    driver.execute_script("""
        var rows = document.querySelectorAll('.item-row');
        // row 0 is rule, row 10 is item 9
        if (rows[10]) rows[10].click();
    """)
    time.sleep(0.5)

    play_info = driver.execute_script("""
        var audio = document.getElementById('audioEl');
        var btn = document.getElementById('btnPlayPause');
        return {
            currentTime: audio.currentTime,
            paused: audio.paused,
            btnText: btn.textContent
        };
    """)
    print("Playing item 9 (after 0.5s):", play_info)
    time.sleep(1.0)

    play_info2 = driver.execute_script("""
        var audio = document.getElementById('audioEl');
        var btn = document.getElementById('btnPlayPause');
        return {
            currentTime: audio.currentTime,
            paused: audio.paused,
            btnText: btn.textContent
        };
    """)
    print("Playing item 9 (after 1.5s):", play_info2)

finally:
    driver.quit()
