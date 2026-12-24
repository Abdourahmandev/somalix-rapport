"""Validators for the 3 retained 2026 problems that accept any valid answer (missed by the keyword filter).
Runs the model's program on each sample and checks its output against the statement's rules; the yes/no part
(possible or not) is compared with the official sample output.
Usage: python3 -I special_checkers.py <lcb_run.py dir> <atcoder_2026_retenus.jsonl> <generations.jsonl> <out.json>"""
import json, subprocess, sys, tempfile, os
sys.path.insert(0, sys.argv[1]); import lcb_run
DATA, GENS, OUT = sys.argv[2:5]

def check_abc474_d(inp, got, exp):
    t = inp.split(); n = int(t[0]); A = list(map(int, t[1:1 + n])); B = list(map(int, t[1 + n:1 + 2 * n]))
    g = got.split(); e = exp.split()
    if e[0] == "No": return g == ["No"], "expected No"
    if g[0] != "Yes" or len(g) != n + 1: return False, "format"
    W = list(map(int, g[1:]))
    if not all(1 <= w <= 10 ** 18 for w in W): return False, "W out of range"
    return sum(a * w for a, w in zip(A, W)) > sum(b * w for b, w in zip(B, W)), "Takahashi heavier?"

def check_arc225_a(inp, got, exp):
    t = inp.split(); n = int(t[0]); X = [list(map(int, t[1 + i * n:1 + (i + 1) * n])) for i in range(n)]
    g = got.split()
    if len(g) != n * n: return False, "format"
    Y = [list(map(int, g[i * n:(i + 1) * n])) for i in range(n)]
    if not all(1 <= v <= 4 for row in Y for v in row): return False, "colour out of range"
    for i in range(n):
        for j in range(n):
            for di, dj in ((0, 1), (1, 0)):
                a, b = i + di, j + dj
                if a >= n or b >= n: continue
                dx, dy = abs(X[i][j] - X[a][b]), abs(Y[i][j] - Y[a][b])
                if dx == 1 and dy < 2: return False, f"rule 1 broken at ({i},{j})"
                if dx >= 2 and dy > 1: return False, f"rule 2 broken at ({i},{j})"
    return True, "ok"

def check_arc230_b(inp, got, exp):
    t = inp.split(); p = 0; T = int(t[p]); p += 1
    g = got.split(); q = 0; e = exp.split(); r = 0
    for _ in range(T):
        n = int(t[p]); p += 1
        X = list(map(int, t[p:p + n])); p += n; Y = list(map(int, t[p:p + n])); p += n
        A = list(map(int, t[p:p + n])); p += n; B = list(map(int, t[p:p + n])); p += n
        ek = int(e[r]); r += 1
        if ek != -1: r += 3 * ek
        if q >= len(g): return False, "output too short"
        k = int(g[q]); q += 1
        if (ek == -1) != (k == -1): return False, f"possible/impossible differs (expected {ek}, got {k})"
        if k == -1: continue
        if not 0 <= k <= 2 * n: return False, "K out of range"
        for _ in range(k):
            op, l, rr = g[q], int(g[q + 1]), int(g[q + 2]); q += 3
            if not 1 <= l <= rr <= n: return False, "bad l r"
            v = (X if op == "chmax" else Y)[rr - l]
            for i in range(l - 1, rr): A[i] = max(A[i], v) if op == "chmax" else min(A[i], v)
        if A != B: return False, "A does not become B"
    return q == len(g), "trailing output" if q != len(g) else "ok"

CHECKERS = {"abc474_d": check_abc474_d, "arc225_a": check_arc225_a, "arc230_b": check_arc230_b}
rows = {r["question_id"]: r for r in lcb_run.load(DATA)}
gens = {}
for l in open(GENS):
    g = json.loads(l)
    if g.get("answer") or g["question_id"] not in gens: gens[g["question_id"]] = g
res = {}
for qid, chk in CHECKERS.items():
    code = lcb_run.extract(gens[qid].get("answer")); verdicts = []
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "sol.py"); open(src, "w").write(code)
        for tc in rows[qid]["tests"]:
            p = subprocess.run([sys.executable, "-I", src], input=tc["input"], capture_output=True, text=True, timeout=10, cwd=d)
            try: ok, why = chk(tc["input"], p.stdout, tc["output"])
            except Exception as ex: ok, why = False, f"checker error: {ex}"
            verdicts.append({"ok": ok, "why": why, "got": p.stdout[:300], "official": tc["output"][:300]})
    res[qid] = {"pass": all(v["ok"] for v in verdicts), "samples": verdicts}
    print(qid, "VALIDE" if res[qid]["pass"] else "INVALIDE", [v["why"] for v in verdicts])
json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
