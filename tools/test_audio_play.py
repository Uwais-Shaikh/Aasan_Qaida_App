from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1600,900')
driver = webdriver.Chrome(options=opts)

try:
    print("Testing audio playback on marker.html...")
    driver.get('http://localhost:8000/tools/marker.html')
    time.sleep(1)

    # Check browser logs
    logs = driver.get_log('browser')
    print("Marker.html browser logs:", logs)

    # Try to play audio element
    play_result = driver.execute_script("""
        const audio = document.getElementById('audioEl');
        console.log('Audio src:', audio.src);
        console.log('Audio readyState:', audio.readyState);
        console.log('Audio networkState:', audio.networkState);
        console.log('Audio error:', audio.error);
        
        return new Promise((resolve) => {
            const p = audio.play();
            if (p !== undefined) {
                p.then(() => {
                    resolve({ ok: true, currentTime: audio.currentTime, paused: audio.paused });
                }).catch(err => {
                    resolve({ ok: false, error: err.name + ': ' + err.message, readyState: audio.readyState, networkState: audio.networkState });
                });
            } else {
                resolve({ ok: true, legacy: true });
            }
        });
    """)
    print("Play result on marker.html:", play_result)

    # Also test main app /web/
    print("\nTesting audio playback on /web/...")
    driver.get('http://localhost:8000/web/')
    time.sleep(1.5)
    
    logs_app = driver.get_log('browser')
    print("App browser logs:", logs_app)

    play_tile_res = driver.execute_script("""
        const tiles = document.querySelectorAll('.tile, .line');
        if (tiles.length === 0) return { ok: false, error: 'no tiles' };
        tiles[0].click();
        const p = window.QaidaApp ? window.QaidaApp.player : null;
        return {
            ok: true,
            tileClicked: tiles[0].innerText,
            playerItem: p ? p.item : null
        };
    """)
    print("App tile click result:", play_tile_res)
    time.sleep(1)

finally:
    driver.quit()
