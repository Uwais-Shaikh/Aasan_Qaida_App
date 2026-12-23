"""Local development & audio marker server for Qaida TV.

Provides static file serving and API endpoints:
  POST /api/save-timings
  Saves content/timings/<key>.json, updates item texts if changed, and immediately re-slices the audio.

  POST /api/save-item-text
  Updates a single item's Arabic text directly in content/qaida.txt and rebuilds web/data/screens.js.

Usage:
  py tools/serve.py [port]   (default: 8000)
"""
import http.server
import io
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


class LimitedStream(io.RawIOBase):
    """Wrapper that reads only up to `length` bytes from an underlying stream."""
    def __init__(self, f, length):
        self.f = f
        self.remaining = length

    def readinto(self, b):
        if self.remaining <= 0:
            return 0
        to_read = min(len(b), self.remaining)
        chunk = self.f.read(to_read)
        if not chunk:
            return 0
        n = len(chunk)
        b[:n] = chunk
        self.remaining -= n
        return n

    def readable(self):
        return True

    def close(self):
        self.f.close()


class QaidaEditorHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Range")
        self.send_header("Access-Control-Expose-Headers", "Content-Range, Content-Length, Accept-Ranges")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.exists(path) or os.path.isdir(path):
            return super().send_head()

        range_header = self.headers.get("Range")
        if not range_header or not range_header.startswith("bytes="):
            return super().send_head()

        try:
            total_size = os.path.getsize(path)
            parts = range_header.replace("bytes=", "").split("-")
            start = int(parts[0]) if parts[0] else 0
            end = int(parts[1]) if parts[1] else total_size - 1
            if start >= total_size or end >= total_size or start > end:
                self.send_error(416, "Requested Range Not Satisfiable")
                return None

            length = end - start + 1
            f = open(path, "rb")
            f.seek(start)

            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Content-Range", f"bytes {start}-{end}/{total_size}")
            self.send_header("Content-Length", str(length))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            return io.BufferedReader(LimitedStream(f, length))
        except Exception:
            return super().send_head()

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
        if self.path == "/api/save-item-text":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(body)
                key = data.get("key")
                index = data.get("index")
                text = data.get("text")

                if not key or index is None or text is None:
                    self.send_json(400, {"ok": False, "error": "Missing key, index, or text"})
                    return

                import qaida_updater
                changed = qaida_updater.update_item_text(key, int(index), str(text).strip())
                self.send_json(200, {
                    "ok": True,
                    "changed": changed,
                    "key": key,
                    "index": index,
                    "text": text,
                    "message": f"Successfully updated item {index} to '{text}' in Qaida and rebuilt screens!"
                })
            except Exception as e:
                self.send_json(500, {"ok": False, "error": str(e)})
            return

        if self.path == "/api/save-timings":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(body)
                key = data.get("key")
                rule = data.get("rule", None)
                intro = data.get("intro", None)
                segments = data.get("segments", [])
                parts = data.get("parts", {})
                items_text = data.get("items", None)

                if not key:
                    self.send_json(400, {"ok": False, "error": "Missing key in payload"})
                    return

                # If items text was modified, update content/qaida.txt & rebuild screens
                if items_text and isinstance(items_text, list):
                    try:
                        import qaida_updater
                        qaida_updater.update_track_items(key, items_text)
                    except Exception as err:
                        print("Error updating track items in qaida.txt:", err)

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
                if intro is not None:
                    out_data["intro"] = intro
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

                counts, rules, intros, timings, marker = split_audio.load_existing_data()
                n, parts_out, marker_info, has_rule, has_intro = split_audio.process_track(key, rec_path, tracks, force_auto=False)
                if n is not None:
                    counts[key] = n
                    rules[key] = has_rule
                    intros[key] = has_intro
                    timings[key] = parts_out
                    marker[key] = marker_info
                    split_audio.save_data(counts, rules, intros, timings, marker)

                self.send_json(200, {
                    "ok": True,
                    "count": n,
                    "key": key,
                    "message": f"Successfully saved content/timings/{key}.json, updated screens and sliced {n} clips!"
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
