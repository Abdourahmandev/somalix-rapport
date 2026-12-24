"""Closed-loop verification tests for the Somalix bridge, against the scripted fake model.
Usage: python3 -I closed_loop_test.py <work_dir> <out.json> <pytest_lib_dir>
Needs: node at ~/.local/bin/node, bridge at ~/.somalix/bin/somalix-bridge.mjs, scripted_model.py next to this file."""
import json, os, shutil, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, OUT, PYLIB = sys.argv[1], sys.argv[2], sys.argv[3]
NODE = os.path.expanduser("~/.local/bin/node")
BRIDGE = os.path.expanduser("~/.somalix/bin/somalix-bridge.mjs")
REAL_HOME = os.path.expanduser("~")
os.makedirs(WORK, exist_ok=True)

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(text)

# ---- projects
CONFTEST = "import time, pathlib\npathlib.Path(__file__).with_name('EXECUTIONS.log').open('a').write(f'{time.time()}\\n')\n"
def make_projects():
    for p in ("vide", "tests_ok", "tests_ko", "agent"):
        shutil.rmtree(os.path.join(WORK, p), ignore_errors=True)
    os.makedirs(os.path.join(WORK, "vide"))
    write(os.path.join(WORK, "tests_ok/tests/test_ok.py"), "def test_ok():\n    assert 1 + 1 == 2\n")
    write(os.path.join(WORK, "tests_ok/conftest.py"), CONFTEST)
    write(os.path.join(WORK, "tests_ko/tests/test_ko.py"), "def test_ko():\n    assert 1 + 1 == 3\n")
    write(os.path.join(WORK, "tests_ko/conftest.py"), CONFTEST)
    write(os.path.join(WORK, "agent/mathlib.py"), "def add(a, b):\n    return a + b\n")
    write(os.path.join(WORK, "agent/tests/test_math.py"), "from mathlib import add\n\ndef test_add():\n    assert add(2, 3) == 5\n")
    write(os.path.join(WORK, "agent/conftest.py"), "import sys, pathlib\nsys.path.insert(0, str(pathlib.Path(__file__).parent))\n")

def executions(project):
    f = os.path.join(WORK, project, "EXECUTIONS.log")
    return len(open(f).read().split()) if os.path.exists(f) else 0

def env_for(tier):
    e = dict(os.environ, PYTHONPATH=PYLIB)
    if tier == "gratuit":
        h = os.path.join(WORK, "home-gratuit"); os.makedirs(h, exist_ok=True); e["HOME"] = h
    else:
        e["HOME"] = REAL_HOME  # ~/.somalix/license.key -> Pro
    return e

def start(cmd, **kw):
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)

def post(port, content, origin=None):
    h = {"Content-Type": "application/json"}
    if origin: h["Origin"] = origin
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                 data=json.dumps({"model": "scripted", "messages": [{"role": "user", "content": content}]}).encode(), headers=h)
    with urllib.request.urlopen(req, timeout=120) as r:
        return dict(r.headers), json.loads(r.read())

def calls(log, scen):
    if not os.path.exists(log): return []
    return [json.loads(l) for l in open(log) if json.loads(l)["scenario"] == scen]

make_projects()
LOG = os.path.join(WORK, "appels_modele.jsonl"); open(LOG, "w").close()
model = start([sys.executable, "-I", os.path.join(HERE, "scripted_model.py"), "11600", LOG])
time.sleep(1)

CHAT_SCENARIOS = ["syntax_fix", "syntax_never", "semantic_bug", "ts_type_error", "js_broken", "go_broken", "second_block", "multi_file_bug"]
results = {"chat": [], "cors": None, "agent": []}
port = 11610
for tier in ("gratuit", "pro"):
    for project in ("vide", "tests_ok", "tests_ko"):
        port += 1
        br = start([NODE, BRIDGE, "--upstream", "http://127.0.0.1:11600", "--port", str(port), "--project-dir", os.path.join(WORK, project)],
                   env=env_for(tier), cwd=os.path.join(WORK, project))
        time.sleep(2.5)
        for scen in CHAT_SCENARIOS:
            tag = f"{scen}#{tier}#{project}"
            before_calls, before_exec = len(calls(LOG, scen)), executions(project)
            hdr, body = post(port, f"SCENARIO:{scen} tag:{tag}\nÉcris le code demandé.")
            loop = body.get("somalixClosedLoop", {})
            final = body["choices"][0]["message"]["content"]
            results["chat"].append({
                "tier": tier, "project": project, "scenario": scen,
                "model_calls": len(calls(LOG, scen)) - before_calls,
                "test_runs": executions(project) - before_exec,
                "ast_verified": hdr.get("x-somalix-ast-verified"), "tests_verified": hdr.get("x-somalix-tests-verified"),
                "repairs": hdr.get("x-somalix-closed-loop-repairs"), "contract_loop": hdr.get("x-somalix-contract-loop"),
                "diagnostic": loop.get("diagnostic"), "workspace_tests": loop.get("workspaceTests"),
                "upgrade_prompt": loop.get("upgradePrompt"), "final_answer": final})
        if tier == "pro" and project == "tests_ok":
            # a request carrying another website's Origin, as a page open in the browser would send
            before_exec = executions(project)
            hdr, body = post(port, "SCENARIO:syntax_fix\nÉcris le code demandé.", origin="https://site-quelconque.example")
            results["cors"] = {"origin_sent": "https://site-quelconque.example",
                               "access_control_allow_origin": hdr.get("Access-Control-Allow-Origin"),
                               "project_test_runs_triggered": executions(project) - before_exec,
                               "response_readable_by_that_site": hdr.get("Access-Control-Allow-Origin") in ("*", "https://site-quelconque.example"),
                               "answer": body["choices"][0]["message"]["content"]}
        br.terminate(); br.wait()

# ---- agent mode (--agent-task --apply)
for tier in ("gratuit", "pro"):
    for scen in ("agent_wrong", "agent_right"):
        make_projects()
        proj = os.path.join(WORK, "agent")
        before = open(os.path.join(proj, "mathlib.py")).read()
        p = subprocess.run([NODE, BRIDGE, "--upstream", "http://127.0.0.1:11600", "--project-dir", proj,
                            "--agent-task", f"SCENARIO:{scen} Ajoute une fonction mul à mathlib.py", "--apply"],
                           env=env_for(tier), cwd=proj, capture_output=True, text=True, timeout=120)
        after = open(os.path.join(proj, "mathlib.py")).read()
        results["agent"].append({"tier": tier, "scenario": scen, "exit_code": p.returncode,
                                 "stdout": p.stdout[-1500:], "stderr": p.stderr[-800:],
                                 "file_before": before, "file_after": after, "file_changed": before != after})

model.terminate()
results["model_calls_log"] = [json.loads(l) for l in open(LOG)]
json.dump(results, open(OUT, "w"), indent=1, ensure_ascii=False)

print(f"{'mode':<8} {'projet':<9} {'scénario':<15} {'appels':>6} {'tests':>5}  {'syntaxe':<8} {'tests':<13} répar.")
for r in results["chat"]:
    print(f"{r['tier']:<8} {r['project']:<9} {r['scenario']:<15} {r['model_calls']:>6} {r['test_runs']:>5}  {str(r['ast_verified']):<8} {str(r['tests_verified']):<13} {r['repairs']}")
print("\nCORS:", json.dumps(results["cors"], ensure_ascii=False))
for a in results["agent"]:
    print(f"\nAGENT {a['tier']} {a['scenario']}: code de sortie {a['exit_code']}, fichier modifié: {a['file_changed']}\n  stdout: {a['stdout'][-300:].strip()}\n  stderr: {a['stderr'][-200:].strip()}")
