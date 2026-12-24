"""Scripted fake model for testing the Somalix bridge's closed loop.
The first user message names a scenario ("SCENARIO:<name>"); the reply depends on how many assistant
turns the conversation already holds (0 = first answer, 1 = first repair, ...). Every call is logged.
Usage: python3 -I scripted_model.py <port> <log.jsonl>"""
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, LOG = int(sys.argv[1]), sys.argv[2]
F = "```"
BROKEN_PY = F + "python\ndef add(a, b)\n    return a + b\n" + F
GOOD_PY = F + "python\ndef add(a, b):\n    return a + b\n" + F
WRONG_PY = F + "python\ndef add(a, b):\n    return a - b\n" + F  # valid syntax, wrong result

SCENARIOS = {
    "syntax_fix":   [BROKEN_PY, GOOD_PY],
    "syntax_never": [BROKEN_PY] * 6,
    "semantic_bug": [WRONG_PY],
    "ts_type_error": [F + "typescript\nconst total: number = \"douze\";\nfunction f(x: number): string { return x; }\n" + F],
    "js_broken":    [F + "javascript\nfunction f( {\n  return 1;\n}\n" + F],
    "go_broken":    [F + "go\npackage main\nfunc main() {\n  fmt.Println(\"x\"\n" + F],
    "second_block": [GOOD_PY + "\n\nEt la version avancée :\n\n" + F + "python\ndef mul(a, b)\n    return a * b\n" + F],
    "multi_file_bug": [F + "python:calc/types.py\nfrom dataclasses import dataclass\n@dataclass\nclass Pair:\n    a: int\n    b: int\n" + F
                       + "\n\n" + F + "python:calc/ops.py\nfrom calc.types import Pair\ndef add(p: Pair) -> int:\n    return p.a - p.b\n" + F],
    # agent mode: edit a project file
    "agent_wrong":  [F + "python:mathlib.py\ndef add(a, b):\n    return a - b\n" + F],
    "agent_right":  [F + "python:mathlib.py\ndef add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n" + F],
}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._send({"object": "list", "data": [{"id": "scripted"}]} if "models" in self.path else {"models": []})
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        msgs = body.get("messages", [])
        scen = next((m["content"].split("SCENARIO:")[1].split()[0] for m in msgs
                     if m.get("role") == "user" and isinstance(m.get("content"), str) and "SCENARIO:" in m["content"]), "none")
        attempt = sum(1 for m in msgs if m.get("role") == "assistant")
        seq = SCENARIOS.get(scen, ["OK"])
        reply = seq[min(attempt, len(seq) - 1)]
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.time(), "scenario": scen, "attempt": attempt,
                                "last_user_message": next((m["content"] for m in reversed(msgs) if m.get("role") == "user"), ""),
                                "reply": reply}, ensure_ascii=False) + "\n")
        self._send({"id": "x", "object": "chat.completion", "model": "scripted",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": reply}, "finish_reason": "stop"}]})

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
