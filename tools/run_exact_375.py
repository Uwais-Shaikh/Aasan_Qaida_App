import http.server, socketserver, threading, subprocess, time, os, urllib.parse

PORT = 8090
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

diag_html = """<!DOCTYPE html><html><body>
<iframe id="frameHome" src="index.html" style="width: 375px; height: 667px; border: 1px solid black;"></iframe>
<iframe id="frameLesson" src="index.html?p=11" style="width: 375px; height: 667px; border: 1px solid black;"></iframe>
<script>
window.addEventListener('load', () => {
  setTimeout(() => {
    const fHome = document.getElementById('frameHome').contentWindow;
    const fLesson = document.getElementById('frameLesson').contentWindow;
    const homeDoc = fHome.document.documentElement;
    const lessonDoc = fLesson.document.documentElement;

    const info = {
      home: {
        innerWidth: fHome.innerWidth,
        scrollWidth: homeDoc.scrollWidth,
        hasHorizontalScroll: homeDoc.scrollWidth > fHome.innerWidth
      },
      lesson: {
        innerWidth: fLesson.innerWidth,
        scrollWidth: lessonDoc.scrollWidth,
        hasHorizontalScroll: lessonDoc.scrollWidth > fLesson.innerWidth
      }
    };
    fetch('/log?d=' + encodeURIComponent(JSON.stringify(info)));
  }, 800);
});
</script>
</body></html>"""

with open('test_iframe.html', 'w', encoding='utf-8') as f:
    f.write(diag_html)

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
p = subprocess.Popen([edge_path, '--headless=new', '--disable-gpu', '--window-size=1000,1000',
                      f'http://127.0.0.1:{PORT}/test_iframe.html'])

for _ in range(60):
    if data_received:
        break
    time.sleep(0.1)

p.terminate()
httpd.shutdown()
if os.path.exists('test_iframe.html'): os.remove('test_iframe.html')
print('EXACT 375PX TEST RESULT:', data_received)
