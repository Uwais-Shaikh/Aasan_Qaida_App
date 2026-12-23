"""Selenium test to capture Screen 4 in B&W theme.
"""
import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

options = Options()
options.add_argument('--headless=new')
options.add_argument('--window-size=1920,1080')

driver = webdriver.Chrome(options=options)
try:
    driver.get("http://localhost:8000/web/index.html?screen=4")
    time.sleep(1.0)

    # Check theme. If not theme-bw, click theme toggle or add class
    is_bw = driver.execute_script("return document.body.classList.contains('theme-bw');")
    print("Initial is_bw:", is_bw)
    if not is_bw:
        btn_theme = driver.find_elements(By.ID, 'btnToggleTheme')
        if btn_theme:
            btn_theme[0].click()
            time.sleep(0.5)
            is_bw = driver.execute_script("return document.body.classList.contains('theme-bw');")
            print("After click is_bw:", is_bw)

    driver.save_screenshot("tools/before_fix_screen_4_bw.png")
    print("Saved tools/before_fix_screen_4_bw.png")

finally:
    driver.quit()
