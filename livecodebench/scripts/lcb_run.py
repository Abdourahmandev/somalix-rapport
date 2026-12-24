"""LiveCodeBench (code generation, release v6 add-on) against the Somalix hosted API.
Step 1 (generate): asks the model each problem with the official LiveCodeBench prompt; answers saved to generations.jsonl
  (resumable: problems already answered are skipped).
Step 2 (evaluate): runs the last ```python block of each answer on all public + hidden tests.
Usage: python3 -I lcb_run.py generate <test6.jsonl> <out_dir> [model]
       python3 -I lcb_run.py evaluate <test6.jsonl> <out_dir>"""
import base64, concurrent.futures as cf, io, json, os, pickle, re, resource, subprocess, sys, tempfile, time, urllib.request, zlib

API = "https://cogninet.ca/api/somalix/v1/chat/completions"
SYSTEM = ("You are an expert Python programmer. You will be given a question (problem specification) and will generate "
          "a correct Python program that matches the specification and passes all tests.")
FMT_STDIN = ("### Format: Read the inputs from stdin solve the problem and write the answer to stdout (do not directly test on "
             "the sample inputs). Enclose your code within delimiters as follows. Ensure that when the python program runs, it "
             "reads the inputs, runs the algorithm and writes output to STDOUT.\n```python\n# YOUR CODE HERE\n```\n\n")
FMT_CALL = "### Format: You will use the following starter code to write the solution to the problem and enclose your code within delimiters.\n```python\n{}\n```\n\n"
TEST_TIMEOUT = 10      # seconds per test case
MEM_LIMIT = 1 << 30    # 1 GiB per run

class StrOnly(pickle.Unpickler):          # hidden tests are a pickled str: refuse anything else
    def find_class(self, module, name): raise pickle.UnpicklingError(f"refused {module}.{name}")

def load(path):
    rows = [json.loads(l) for l in open(path)]
    for r in rows:
        pub = json.loads(r["public_test_cases"])
        priv = r["private_test_cases"]
        try: priv = json.loads(priv)
        except Exception: priv = json.loads(StrOnly(io.BytesIO(zlib.decompress(base64.b64decode(priv)))).load())
        r["tests"] = pub + priv; r["n_public"] = len(pub)
        r["func_name"] = json.loads(r["metadata"] or "{}").get("func_name")
    return rows

def prompt(r):
    fmt = FMT_CALL.format(r["starter_code"]) if r["starter_code"] else FMT_STDIN
    return f"### Question:\n{r['question_content']}\n\n{fmt}### Answer: (use the provided format with backticks)\n\n"

def ask(r, model, tok):
    body = {"model": model, "temperature": 0.2, "stream": True,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt(r)}]}
    for attempt in range(3):
        t0 = time.time(); parts = []; usage = None; first = None
        try:
            req = urllib.request.Request(API, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok})
            with urllib.request.urlopen(req, timeout=600) as resp:
                hdr = dict(resp.headers)
                for line in resp:
                    line = line.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"): continue
                    data = line[5:].strip()
                    if data == "[DONE]": break
                    ev = json.loads(data)
                    usage = ev.get("usage") or usage
                    for ch in ev.get("choices") or []:
                        piece = (ch.get("delta") or {}).get("content") or ""
                        if piece and first is None: first = round(time.time() - t0, 1)
                        parts.append(piece)
            ans = "".join(parts)
            if not ans.strip(): raise ValueError("empty answer")
            return {"question_id": r["question_id"], "answer": ans, "usage": usage, "seconds": round(time.time() - t0, 1),
                    "first_token_seconds": first, "route": hdr.get("x-somalix-route-tier"), "attempts": attempt + 1}
        except Exception as e:
            err = f"{type(e).__name__}: {e}"; time.sleep(10 * (attempt + 1))
    return {"question_id": r["question_id"], "answer": None, "error": err, "attempts": 3}

def generate(rows, out, model):
    tok = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
    path = os.path.join(out, "generations.jsonl")
    done = {json.loads(l)["question_id"] for l in open(path) if json.loads(l).get("answer")} if os.path.exists(path) else set()
    todo = [r for r in rows if r["question_id"] not in done]
    print(f"{len(done)} déjà faits, {len(todo)} à demander", flush=True)
    with cf.ThreadPoolExecutor(6) as ex, open(path, "a") as f:
        futs = [ex.submit(ask, r, model, tok) for r in todo]
        for i, fu in enumerate(cf.as_completed(futs), 1):
            g = fu.result()
            f.write(json.dumps(g, ensure_ascii=False) + "\n"); f.flush()
            state = "OK" if g.get("answer") else "ERREUR " + g.get("error", "")[:60]
            print(f"  {i}/{len(todo)} {g['question_id']} {state} ({g.get('seconds', '-')} s)", flush=True)

def extract(ans):
    blocks = re.findall(r"```(?:python|py|Python3?)?[^\n]*\n(.*?)```", ans or "", re.S)
    return blocks[-1] if blocks else None

def limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEM_LIMIT, MEM_LIMIT)); os.setsid()

def same_stdout(got, exp):
    g, e = [l.strip() for l in got.strip().splitlines()], [l.strip() for l in exp.strip().splitlines()]
    if g == e: return True
    gt, et = " ".join(g).split(), " ".join(e).split()
    if len(gt) != len(et): return False
    for a, b in zip(gt, et):
        if a == b: continue
        try:
            if abs(float(a) - float(b)) > 1e-6 * max(1, abs(float(b))): return False
        except ValueError: return False
    return True

HEADER = ("import sys, math, heapq, bisect, itertools, functools, collections, string, re, random, operator\n"
          "from typing import *\nfrom collections import *\nfrom itertools import *\nfrom functools import *\n"
          "from heapq import *\nfrom bisect import *\nfrom math import *\nfrom builtins import *\nsys.setrecursionlimit(1 << 25)\n")
CALL_HARNESS = r'''
import json as _j, sys as _s, signal as _sg
def _alarm(*a): raise TimeoutError()
_sg.signal(_sg.SIGALRM, _alarm)
_tests = _j.load(open(_s.argv[1]))
for _i, _t in enumerate(_tests):
    _args = [_j.loads(x) for x in _t["input"].split("\n")]
    _exp = _j.loads(_t["output"])
    _sg.alarm(%d)
    try:
        _got = getattr(Solution(), %r)(*_args)
    except TimeoutError:
        print(_j.dumps({"failed": _i, "why": "timeout"})); _s.exit(0)
    except BaseException as _e:
        print(_j.dumps({"failed": _i, "why": "error: " + type(_e).__name__ + ": " + str(_e)[:200]})); _s.exit(0)
    _sg.alarm(0)
    if isinstance(_got, tuple): _got = list(_got)
    _ok = _got == _exp or (isinstance(_got, float) and isinstance(_exp, (int, float)) and abs(_got - _exp) < 1e-5)
    if not _ok:
        print(_j.dumps({"failed": _i, "why": "wrong answer", "got": repr(_got)[:200], "expected": repr(_exp)[:200]})); _s.exit(0)
print(_j.dumps({"failed": None}))
'''

def evaluate_one(r, code):
    if code is None: return {"pass": False, "why": "no code block"}
    with tempfile.TemporaryDirectory() as d:
        if r["func_name"]:
            src = os.path.join(d, "sol.py"); tests = os.path.join(d, "tests.json")
            open(src, "w").write(HEADER + code + "\n" + CALL_HARNESS % (TEST_TIMEOUT, r["func_name"]))
            json.dump(r["tests"], open(tests, "w"))
            try:
                p = subprocess.run([sys.executable, "-I", src, tests], capture_output=True, text=True, cwd=d,
                                   timeout=TEST_TIMEOUT * len(r["tests"]) + 30, preexec_fn=limits)
                res = json.loads(p.stdout.strip().splitlines()[-1])
            except subprocess.TimeoutExpired: return {"pass": False, "why": "timeout (global)"}
            except Exception: return {"pass": False, "why": "crash: " + (p.stderr or "")[-300:]}
            if res["failed"] is None: return {"pass": True, "tests": len(r["tests"])}
            return {"pass": False, "failed_test": res["failed"], "hidden": res["failed"] >= r["n_public"], **{k: v for k, v in res.items() if k != "failed"}}
        src = os.path.join(d, "sol.py"); open(src, "w").write(code)
        for i, t in enumerate(r["tests"]):
            try:
                p = subprocess.run([sys.executable, "-I", src], input=t["input"], capture_output=True, text=True, cwd=d,
                                   timeout=TEST_TIMEOUT, preexec_fn=limits)
            except subprocess.TimeoutExpired:
                return {"pass": False, "failed_test": i, "hidden": i >= r["n_public"], "why": "timeout"}
            if p.returncode != 0:
                return {"pass": False, "failed_test": i, "hidden": i >= r["n_public"], "why": "error: " + p.stderr.strip()[-200:]}
            if not same_stdout(p.stdout, t["output"]):
                return {"pass": False, "failed_test": i, "hidden": i >= r["n_public"], "why": "wrong answer",
                        "got": p.stdout[:200], "expected": t["output"][:200]}
        return {"pass": True, "tests": len(r["tests"])}

def evaluate(rows, out):
    gens = {}
    for l in open(os.path.join(out, "generations.jsonl")):
        g = json.loads(l)
        if g.get("answer") or g["question_id"] not in gens: gens[g["question_id"]] = g
    def job(r):
        g = gens.get(r["question_id"], {})
        t0 = time.time(); res = evaluate_one(r, extract(g.get("answer")))
        return {"question_id": r["question_id"], "title": r["question_title"], "platform": r["platform"],
                "difficulty": r["difficulty"], "contest_date": r["contest_date"][:10], "n_tests": len(r["tests"]),
                "generation_error": g.get("error"), "eval_seconds": round(time.time() - t0, 1), **res}
    with cf.ThreadPoolExecutor(3) as ex:
        results = list(ex.map(job, rows))
    json.dump(results, open(os.path.join(out, "resultats.json"), "w"), indent=1, ensure_ascii=False)
    def rate(sel): return f"{sum(x['pass'] for x in sel)}/{len(sel)} ({100 * sum(x['pass'] for x in sel) / max(1, len(sel)):.1f} %)"
    print("Total            ", rate(results))
    for k in ("easy", "medium", "hard"): print(f"  {k:<15}", rate([x for x in results if x["difficulty"] == k]))
    for k in ("atcoder", "leetcode"): print(f"  {k:<15}", rate([x for x in results if x["platform"] == k]))
    for m in sorted({x["contest_date"][:7] for x in results}): print(f"  {m:<15}", rate([x for x in results if x["contest_date"].startswith(m)]))
    fails = [x for x in results if not x["pass"]]
    why = {}
    for x in fails: why[x.get("why", "").split(":")[0]] = why.get(x.get("why", "").split(":")[0], 0) + 1
    print("Causes d'échec :", why)

if __name__ == "__main__":
    step, data, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    rows = load(data)
    generate(rows, out, sys.argv[4] if len(sys.argv) > 4 else "somalix-coder-13b") if step == "generate" else evaluate(rows, out)
