import http.server, socketserver, threading, subprocess, time, os, urllib.parse, sys, json
from pathlib import Path

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parent.parent
PORT = 8092
os.chdir(str(ROOT))

test_results = None

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global test_results
        if self.path.startswith('/test-results?'):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            test_results = json.loads(qs.get('d', ['[]'])[0])
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'ok')
            return
        super().do_GET()

httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), CustomHandler)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# Create test runner in web/
index_path = ROOT / 'web' / 'index.html'
test_runner_path = ROOT / 'web' / 'test_runner.html'
index_content = index_path.read_text(encoding='utf-8')
test_index = index_content.replace('</body>', '<script src="/tools/test_app_interactive.js"></script></body>')
test_runner_path.write_text(test_index, encoding='utf-8')

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
p = subprocess.Popen([edge_path, '--headless=new', '--disable-gpu', '--window-size=1920,1080',
                      f'http://127.0.0.1:{PORT}/web/test_runner.html'])

for _ in range(150):
    if test_results is not None:
        break
    time.sleep(0.1)

p.terminate()
httpd.shutdown()
if test_runner_path.exists(): test_runner_path.unlink()

if not test_results:
    print('ERROR: Test did not return results within timeout')
    sys.exit(1)

all_passed = True
print('=== INTERACTIVE TEST RESULTS ===')
for item in test_results:
    status = 'PASS' if item['pass'] else 'FAIL'
    print(f'[{status}] {item["test"]}')
    if not item['pass']:
        all_passed = False

if all_passed:
    print('\nALL TESTS PASSED SUCCESSFULLY!')
    sys.exit(0)
else:
    print('\nSOME TESTS FAILED!')
    sys.exit(1)
