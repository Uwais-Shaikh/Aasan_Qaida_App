from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

opts = Options()
opts.add_argument('--headless')
opts.add_argument('--window-size=1920,1080')
driver = webdriver.Chrome(options=opts)

try:
    driver.get('http://localhost:8000/web/')
    time.sleep(1)

    # Open screen 10
    driver.execute_script("window.QaidaApp.openScreen(10);")
    time.sleep(1)
    driver.save_screenshot('tools/screenshot_screen_10.png')
    print("Saved screenshot of Screen 10 to tools/screenshot_screen_10.png")

    # Open screen 11
    driver.execute_script("window.QaidaApp.openScreen(11);")
    time.sleep(1)
    driver.save_screenshot('tools/screenshot_screen_11.png')
    print("Saved screenshot of Screen 11 to tools/screenshot_screen_11.png")

finally:
    driver.quit()
