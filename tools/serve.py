"""Local development & audio marker server for Qaida TV.

Provides static file serving and an API endpoint:
  POST /api/save-timings
  Saves content/timings/<key>.json and immediately re-slices the audio for that track.

Usage:
  py tools/serve.py [port]   (default: 8080)
"""
import http.server
import json
import os
import socketserver
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(str(ROOT))

sys.path.insert(0, str(ROOT / "tools"))
import split_audio

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class QaidaEditorHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        if self.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "/web/")
            self.end_headers()
            return
        super().do_GET()

    def do_POST(self):
        if self.path == "/api/save-timings":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(body)
                key = data.get("key")
                rule = data.get("rule", None)
                segments = data.get("segments", [])
                parts = data.get("parts", {})

                if not key:
                    self.send_json(400, {"ok": False, "error": "Missing key in payload"})
                    return

                # 1. Save content/timings/<key>.json
                out_file = ROOT / "content" / "timings" / f"{key}.json"
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_data = {
                    "key": key,
                    "auto": False,
                    "rule": rule,
                    "segments": segments,
                    "parts": parts
                }
                out_file.write_text(json.dumps(out_data, ensure_ascii=False, indent=1), encoding="utf-8")

                # 2. Re-slice clips for this track
                tracks = json.loads((ROOT / "content" / "tracks.json").read_text(encoding="utf-8"))
                rec_path = None
                for r in (ROOT / "recordings").glob("*.mp3"):
                    if split_audio.key_of(r) == key:
                        rec_path = r
                        break

                if not rec_path:
                    self.send_json(404, {"ok": False, "error": f"Recording for {key} not found"})
                    return

                counts, rules, timings, marker = split_audio.load_existing_data()
                n, parts_out, marker_info, has_rule = split_audio.process_track(key, rec_path, tracks, force_auto=False)
                if n is not None:
                    counts[key] = n
                    rules[key] = has_rule
                    timings[key] = parts_out
                    marker[key] = marker_info
                    split_audio.save_data(counts, rules, timings, marker)

                self.send_json(200, {
                    "ok": True,
                    "count": n,
                    "key": key,
                    "message": f"Successfully saved content/timings/{key}.json and sliced {n} clips!"
                })
            except Exception as e:
                self.send_json(500, {"ok": False, "error": str(e)})
            return

        super().do_POST()

    def send_json(self, status, payload):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))


def get_local_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def main():
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), QaidaEditorHandler)
    server.daemon_threads = True
    local_ip = get_local_ip()
    print(f"Qaida Server running at:")
    print(f"  Local PC:      http://localhost:{PORT}/web/index.html")
    print(f"  Mobile / TV:   http://{local_ip}:{PORT}/web/index.html (same Wi-Fi)")
    print(f"  Marker Editor: http://localhost:{PORT}/tools/marker.html")
    print(f"  Review Tool:   http://localhost:{PORT}/tools/review.html")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
