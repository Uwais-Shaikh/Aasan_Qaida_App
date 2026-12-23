import time, json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

opt = Options()
opt.add_argument('--headless=new')
opt.add_argument('--window-size=1920,1080')
d = webdriver.Chrome(options=opt)
try:
    d.get('http://localhost:8000/web/')
    time.sleep(1)
    d.execute_script('window.QaidaApp.openScreen(58);')
    time.sleep(0.5)
    res = d.execute_script("""
        var grids = document.querySelectorAll('#lessonSheet .grid');
        var g = grids[grids.length - 1];
        var gr = g.getBoundingClientRect();
        var ts = g.querySelectorAll('.tile');
        var first = ts[0].getBoundingClientRect();
        var last = ts[ts.length - 1].getBoundingClientRect();
        var minLeft = Math.min(first.left, last.left);
        var maxRight = Math.max(first.right, last.right);
        var leftMargin = minLeft - gr.left;
        var rightMargin = gr.right - maxRight;
        return {
            tileCount: ts.length,
            leftMargin: leftMargin,
            rightMargin: rightMargin,
            diff: Math.abs(rightMargin - leftMargin)
        };
    """)
    print("Screen 58 BEFORE play:", res)
finally:
    d.quit()
