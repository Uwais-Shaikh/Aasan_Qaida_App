import http.server, socketserver, threading, subprocess, time, os, urllib.parse

PORT = 8089
os.chdir(r'C:\Projects\qaida-tv\web')

data_received = None

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global data_received
        if self.path.startswith('/log?'):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            data_received = qs.get('d', [''])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'ok')
            return
        super().do_GET()

httpd = socketserver.TCPServer(('127.0.0.1', PORT), CustomHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

diag_html = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1.0"><link rel="stylesheet" href="css/app.css"></head>
<body>
<div id="app">
  <div id="screenHome" class="screen active">
    <div class="bar"><span class="logo">Aasan</span></div>
    <div class="home">
      <div class="hello">Assalamu alaikum!</div>
      <div class="cards" id="homeCards"></div>
    </div>
  </div>
</div>
<script src="data/content.js"></script>
<script src="js/arabic.js"></script>
<script src="js/nav.js"></script>
<script src="js/player.js"></script>
<script src="js/app.js"></script>
<script>
window.addEventListener('load', () => {
  setTimeout(() => {
    const cards = document.querySelectorAll('.card');
    const info = {
      windowWidth: window.innerWidth,
      docScrollWidth: document.documentElement.scrollWidth,
      cardsRect: document.querySelector('.cards')?.getBoundingClientRect(),
      c0: cards[0]?.getBoundingClientRect(),
      c1: cards[1]?.getBoundingClientRect(),
    };
    fetch('/log?d=' + encodeURIComponent(JSON.stringify(info)));
  }, 300);
});
</script>
</body></html>"""

with open('test_diag.html', 'w', encoding='utf-8') as f:
    f.write(diag_html)

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
p = subprocess.Popen([edge_path, '--headless=new', '--disable-gpu', '--window-size=375,667',
                      f'http://127.0.0.1:{PORT}/test_diag.html'])

for _ in range(60):
    if data_received:
        break
    time.sleep(0.1)

p.terminate()
httpd.shutdown()
if os.path.exists('test_diag.html'): os.remove('test_diag.html')
print('DIAG RESULT:', data_received)
