"""Fake OpenAI-compatible model server: records every request body it receives (JSONL) and answers "OK".
Usage: python3 -I fake_upstream.py <port> <log.jsonl>"""
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, LOG = int(sys.argv[1]), sys.argv[2]

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/v1/models"): self._send({"object": "list", "data": [{"id": "fake-model"}]})
        elif self.path.startswith("/api/tags"): self._send({"models": []})
        else: self._send({})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode("utf-8", "replace")
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.time(), "path": self.path, "headers": dict(self.headers), "body": raw}) + "\n")
        self._send({"id": "x", "object": "chat.completion", "model": "fake-model",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}]})

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
