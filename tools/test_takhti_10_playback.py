"""Selenium automated playback and centering test for Takhti 10 (Screens 54, 55, 56, 57, 58).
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

def click_tile(driver, idx):
    driver.execute_script("var t = document.querySelectorAll('#lessonSheet .tile')[arguments[0]]; if (t) t.click();", idx)

driver = webdriver.Chrome(options=options)
try:
    print("=== Testing Takhti 10 Interactive Playback and Layout on Localhost ===")
    driver.get("http://localhost:8000/web/")
    time.sleep(1.0)

    # =========================================================================
    # Screen 54 (Page 48: Tashdeed ki Takhti - 16 tiles)
    # =========================================================================
    print("\n--- Testing Screen 54 (Page 48: Tashdeed) ---")
    driver.execute_script("window.QaidaApp.openScreen(54);")
    time.sleep(0.5)

    tiles = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 54 tiles: {len(tiles)}")
    assert len(tiles) == 16, f"Expected 16 tiles on Screen 54, got {len(tiles)}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 54 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (رَبِّ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 54 Tile 0 (رَبِّ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'رَبِّ'

    # Click Tile 7 (غُلٍّ)
    click_tile(driver, 7)
    time.sleep(0.4)
    info7 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 54 Tile 7 (غُلٍّ): {info7}")
    assert info7['isPlaying'] and info7['text'] == 'غُلٍّ'

    # Click Tile 15 (جُبٍّ)
    click_tile(driver, 15)
    time.sleep(0.4)
    info15 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 54 Tile 15 (جُبٍّ): {info15}")
    assert info15['isPlaying'] and info15['text'] == 'جُبٍّ'
    driver.execute_script("QaidaPlayer.stop();")

    # =========================================================================
    # Screen 55 (Page 49: Tashdeed ki Misaalen - 24 tiles)
    # =========================================================================
    print("\n--- Testing Screen 55 (Page 49 1/2: Tashdeed ki Misaalen) ---")
    driver.execute_script("window.QaidaApp.openScreen(55);")
    time.sleep(0.5)

    tiles55 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 55 tiles: {len(tiles55)}")
    assert len(tiles55) == 24, f"Expected 24 tiles on Screen 55, got {len(tiles55)}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 55 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (دَكًّا)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 55 Tile 0 (دَكًّا): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'دَكًّا'

    # Click Tile 12 (وَتَبَّ)
    click_tile(driver, 12)
    time.sleep(0.4)
    info12 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 55 Tile 12 (وَتَبَّ): {info12}")
    assert info12['isPlaying'] and info12['text'] == 'وَتَبَّ'

    # Click Tile 23 (عِلِّيِّيْنَ)
    click_tile(driver, 23)
    time.sleep(0.4)
    info23 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 55 Tile 23 (عِلِّيِّيْنَ): {info23}")
    assert info23['isPlaying'] and info23['text'] == 'عِلِّيِّيْنَ'
    driver.execute_script("QaidaPlayer.stop();")

    # Check centered row geometry for Row 5 (4 items in 5-col grid)
    geom55 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var g = grids[grids.length - 1]; // last grid has 4 items
        var gr = g.getBoundingClientRect();
        var ts = g.querySelectorAll('.tile');
        var first = ts[0].getBoundingClientRect();
        var last = ts[ts.length - 1].getBoundingClientRect();
        var minLeft = Math.min(first.left, last.left);
        var maxRight = Math.max(first.right, last.right);
        var leftMargin = minLeft - gr.left;
        var rightMargin = gr.right - maxRight;
        return { tileCount: ts.length, leftMargin: Math.round(leftMargin), rightMargin: Math.round(rightMargin), diff: Math.round(Math.abs(rightMargin - leftMargin)) };
    """)
    print(f"Screen 55 Centered Row 4-item geometry: {geom55}")
    assert geom55['diff'] <= 15, f"Screen 55 Row not centered: {geom55}"

    # =========================================================================
    # Screen 56 (Page 49: Imtihaan - 19 tiles, exam mode)
    # =========================================================================
    print("\n--- Testing Screen 56 (Page 49 2/2: Imtihaan) ---")
    driver.execute_script("window.QaidaApp.openScreen(56);")
    time.sleep(0.5)

    tiles56 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 56 tiles: {len(tiles56)}")
    assert len(tiles56) == 19, f"Expected 19 tiles on Screen 56, got {len(tiles56)}"

    # Check centered row geometry for Row 5 (3 items in 4-col grid)
    geom56 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var g = grids[grids.length - 1]; // last grid has 3 items
        var gr = g.getBoundingClientRect();
        var ts = g.querySelectorAll('.tile');
        var first = ts[0].getBoundingClientRect();
        var last = ts[ts.length - 1].getBoundingClientRect();
        var minLeft = Math.min(first.left, last.left);
        var maxRight = Math.max(first.right, last.right);
        var leftMargin = minLeft - gr.left;
        var rightMargin = gr.right - maxRight;
        return { tileCount: ts.length, leftMargin: Math.round(leftMargin), rightMargin: Math.round(rightMargin), diff: Math.round(Math.abs(rightMargin - leftMargin)) };
    """)
    print(f"Screen 56 Centered Row 3-item geometry: {geom56}")
    assert geom56['diff'] <= 15, f"Screen 56 Row not centered: {geom56}"

    # =========================================================================
    # Screen 57 (Page 50: Noon wa Meem Mushaddad - 20 tiles)
    # =========================================================================
    print("\n--- Testing Screen 57 (Page 50: Noon & Meem Mushaddad) ---")
    driver.execute_script("window.QaidaApp.openScreen(57);")
    time.sleep(0.5)

    tiles57 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 57 tiles: {len(tiles57)}")
    assert len(tiles57) == 20, f"Expected 20 tiles on Screen 57, got {len(tiles57)}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 57 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (جَنَّ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 57 Tile 0 (جَنَّ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'جَنَّ'

    # Click Tile 4 (اِنِّيْ)
    click_tile(driver, 4)
    time.sleep(0.4)
    info4 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 57 Tile 4 (اِنِّيْ): {info4}")
    assert info4['isPlaying'] and info4['text'] == 'اِنِّيْ'

    # Click Tile 5 (عَنِّيْ)
    click_tile(driver, 5)
    time.sleep(0.4)
    info5 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 57 Tile 5 (عَنِّيْ): {info5}")
    assert info5['isPlaying'] and info5['text'] == 'عَنِّيْ'

    # Click Tile 10 (ثُمَّ)
    click_tile(driver, 10)
    time.sleep(0.4)
    info10 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 57 Tile 10 (ثُمَّ): {info10}")
    assert info10['isPlaying'] and info10['text'] == 'ثُمَّ'

    # Click Tile 19 (اَتَمَّ)
    click_tile(driver, 19)
    time.sleep(0.4)
    info19 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 57 Tile 19 (اَتَمَّ): {info19}")
    assert info19['isPlaying'] and info19['text'] == 'اَتَمَّ'
    driver.execute_script("QaidaPlayer.stop();")

    # =========================================================================
    # Screen 58 (Page 50: Idghaam-e-Taam - 11 tiles)
    # =========================================================================
    print("\n--- Testing Screen 58 (Page 50: Idghaam-e-Taam) ---")
    driver.execute_script("window.QaidaApp.openScreen(58);")
    time.sleep(0.5)

    tiles58 = driver.find_elements(By.CSS_SELECTOR, '#lessonSheet .tile')
    print(f"Screen 58 tiles: {len(tiles58)}")
    assert len(tiles58) == 11, f"Expected 11 tiles on Screen 58, got {len(tiles58)}"

    # Check centered row geometry for Row 4 (2 items in 3-col grid) BEFORE play
    geom58 = driver.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var g = grids[grids.length - 1]; // last grid has 2 items
        var gr = g.getBoundingClientRect();
        var ts = g.querySelectorAll('.tile');
        var first = ts[0].getBoundingClientRect();
        var last = ts[ts.length - 1].getBoundingClientRect();
        var minLeft = Math.min(first.left, last.left);
        var maxRight = Math.max(first.right, last.right);
        var leftMargin = minLeft - gr.left;
        var rightMargin = gr.right - maxRight;
        return { tileCount: ts.length, leftMargin: Math.round(leftMargin), rightMargin: Math.round(rightMargin), diff: Math.round(Math.abs(rightMargin - leftMargin)) };
    """)
    print(f"Screen 58 Centered Row 2-item geometry: {geom58}")
    assert geom58['diff'] <= 2, f"Screen 58 Row not centered: {geom58}"

    # Test rule
    btn_rule = driver.find_elements(By.ID, 'btnPlayRule')
    if btn_rule:
        btn_rule[0].click()
        time.sleep(0.4)
        is_playing = driver.execute_script("return QaidaPlayer.isPlaying();")
        is_rule = driver.execute_script("return QaidaPlayer.isRulePlaying();")
        print(f"Screen 58 Rule: isPlaying={is_playing}, isRule={is_rule}")
        assert is_playing and is_rule, "Rule should be playing"
        driver.execute_script("QaidaPlayer.stop();")
        time.sleep(0.3)

    # Click Tile 0 (كِدْتُّ)
    click_tile(driver, 0)
    time.sleep(0.4)
    info0 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 58 Tile 0 (كِدْتُّ): {info0}")
    assert info0['isPlaying'] and info0['text'] == 'كِدْتُّ'

    # Click Tile 5 (اِذْ ظَّلَمُوْا)
    click_tile(driver, 5)
    time.sleep(0.4)
    info5 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 58 Tile 5 (اِذْ ظَّلَمُوْا): {info5}")
    assert info5['isPlaying'] and info5['text'] == 'اِذْ ظَّلَمُوْا'

    # Click Tile 10 (قَدْ دَّخَلُوْا)
    click_tile(driver, 10)
    time.sleep(0.4)
    info10 = driver.execute_script("""
        var p = document.querySelector('#lessonSheet .tile.play');
        return { isPlaying: QaidaPlayer.isPlaying(), text: p ? p.getAttribute('data-t') : null };
    """)
    print(f"Screen 58 Tile 10 (قَدْ دَّخَلُوْا): {info10}")
    assert info10['isPlaying'] and info10['text'] == 'قَدْ دَّخَلُوْا'
    driver.execute_script("QaidaPlayer.stop();")

    print("\n>>> ALL TAKHTI 10 PLAYBACK & CENTERING TESTS PASSED 100%! <<<")
finally:
    driver.quit()
