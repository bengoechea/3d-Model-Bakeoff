#!/usr/bin/env python3
"""Local review server: static files from a project root + POST /feedback (the agent mirror).
usage: python3 review_server.py <project_root> [port]   (binds 127.0.0.1 only; stdlib only)"""
import http.server, json, os, sys, datetime, functools
ROOT = os.path.abspath(sys.argv[1]); PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
FEED = os.path.join(ROOT, "review", "feedback")
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()
    def _json(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.split("?")[0] == "/health": return self._json(200, {"ok": True, "root": ROOT})
        if self.path.split("?")[0] == "/feedback":
            files = sorted(f for f in os.listdir(FEED) if f.endswith(".json")) if os.path.isdir(FEED) else []
            return self._json(200, {"files": ["review/feedback/" + f for f in files]})
        return super().do_GET()
    def do_POST(self):
        if self.path.split("?")[0] != "/feedback": return self._json(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 5_000_000: return self._json(413, {"error": "bad size"})
        try: data = json.loads(self.rfile.read(n))
        except Exception as e: return self._json(400, {"error": "invalid json: %s" % e})
        os.makedirs(FEED, exist_ok=True)
        name = "avatar-feedback-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".json"
        data["receivedAt"] = datetime.datetime.now().astimezone().isoformat()
        with open(os.path.join(FEED, name), "w") as f: json.dump(data, f, indent=2)
        self._json(200, {"saved": "review/feedback/" + name})
    def log_message(self, fmt, *a): sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % a))
if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(H, directory=ROOT))
    print("serving %s on http://127.0.0.1:%d" % (ROOT, PORT), flush=True); srv.serve_forever()
