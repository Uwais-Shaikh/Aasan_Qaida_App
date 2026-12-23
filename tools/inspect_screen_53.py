import time, json, sys
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

sys.stdout.reconfigure(encoding='utf-8')

opt = Options()
opt.add_argument('--headless=new')
opt.add_argument('--window-size=1920,1080')
d = webdriver.Chrome(options=opt)
try:
    d.get('http://localhost:8000/web/')
    time.sleep(1)
    d.execute_script('window.QaidaApp.openScreen(53);')
    time.sleep(0.5)
    res = d.execute_script("""
        var gs = Array.from(document.querySelectorAll("#lessonSheet .grid")).map((g, idx) => {
            var gr = g.getBoundingClientRect();
            var ts = Array.from(g.querySelectorAll(".tile")).map(t => {
                var r = t.getBoundingClientRect();
                return { text: t.innerText.trim(), left: r.left, right: r.right, width: r.width };
            });
            return {
                idx: idx,
                style: g.getAttribute("style"),
                gridLeft: gr.left,
                gridRight: gr.right,
                gridWidth: gr.width,
                tileCount: ts.length,
                tiles: ts
            };
        });
        return gs;
    """)
    for g in res:
        print(f"Grid {g['idx']}: count={g['tileCount']}, width={g['gridWidth']}, style={g['style']}")
        if g['tileCount'] > 0:
            first = g['tiles'][0]
            last = g['tiles'][-1]
            min_l = min(first['left'], last['left'])
            max_r = max(first['right'], last['right'])
            print(f"   First: '{first['text']}' L={first['left']} R={first['right']}")
            print(f"   Last:  '{last['text']}' L={last['left']} R={last['right']}")
            print(f"   Grid L={g['gridLeft']} R={g['gridRight']}")
            print(f"   Margin L={min_l - g['gridLeft']:.2f}, Margin R={g['gridRight'] - max_r:.2f}")
finally:
    d.quit()
