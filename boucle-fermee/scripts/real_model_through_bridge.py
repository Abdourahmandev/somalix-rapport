"""Run the 10 benchmark tasks through the Somalix bridge (Pro) wired to the real hosted model.
A local relay adds the API token (the bridge cannot send one). Records repairs and whether the final code passes
the hidden tests. Usage: python3 -I real_model_through_bridge.py <bench.py> <work_dir> <out.json>"""
import ast, json, os, re, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BENCH, WORK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(WORK, exist_ok=True)
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
API = "https://cogninet.ca/api/somalix/v1/chat/completions"
tree = ast.parse(open(BENCH).read())
TASKS = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TASKS")
SUFFIX = "\n\nReply with only one Python code block containing the implementation. No example usage, no input()."
RELAY_CALLS = []

class Relay(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps({"object": "list", "data": [{"id": "somalix-coder-13b"}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
        body["stream"] = False; body["model"] = "somalix-coder-13b"
        RELAY_CALLS.append({"t": time.time(), "n_messages": len(body.get("messages", [])),
                            "last_user": next((m["content"][:300] for m in reversed(body["messages"]) if m["role"] == "user"), "")})
        req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})
        with urllib.request.urlopen(req, timeout=300) as r: b = r.read()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

srv = ThreadingHTTPServer(("127.0.0.1", 11700), Relay)
threading.Thread(target=srv.serve_forever, daemon=True).start()
proj = os.path.join(WORK, "projet_vide"); os.makedirs(proj, exist_ok=True)
br = subprocess.Popen([os.path.expanduser("~/.local/bin/node"), os.path.expanduser("~/.somalix/bin/somalix-bridge.mjs"),
                       "--upstream", "http://127.0.0.1:11700", "--port", "11701", "--project-dir", proj],
                      cwd=proj, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(3)
res = []
for name, level, prompt, tests in TASKS:
    n0 = len(RELAY_CALLS)
    req = urllib.request.Request("http://127.0.0.1:11701/v1/chat/completions",
                                 data=json.dumps({"model": "somalix-coder-13b", "messages": [{"role": "user", "content": prompt + SUFFIX}]}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        hdr = dict(r.headers); d = json.loads(r.read())
    text = d["choices"][0]["message"]["content"]
    blocks = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
    code = max(blocks, key=len) if blocks else text
    f = os.path.join(WORK, name + ".py"); open(f, "w").write(code + "\n\n# ---- hidden tests ----\n" + tests)
    try:
        ok = subprocess.run([sys.executable, "-I", f], capture_output=True, timeout=30, cwd=WORK).returncode == 0
    except subprocess.TimeoutExpired:
        ok = False
    res.append({"task": name, "level": level, "model_calls": len(RELAY_CALLS) - n0, "repairs": hdr.get("x-somalix-closed-loop-repairs"),
                "ast_verified": hdr.get("x-somalix-ast-verified"), "hidden_tests_pass": ok})
    print(f"{name:<14} appels modèle: {res[-1]['model_calls']}  réparations: {res[-1]['repairs']}  syntaxe: {res[-1]['ast_verified']:<7}  tests cachés: {'PASS' if ok else 'FAIL'}")
br.terminate(); srv.shutdown()
json.dump({"results": res, "relay_calls": RELAY_CALLS}, open(OUT, "w"), indent=1, ensure_ascii=False)
print(f"\nRéparations déclenchées : {sum(int(r['repairs'] or 0) for r in res)} | tests cachés réussis : {sum(r['hidden_tests_pass'] for r in res)}/{len(res)}")
