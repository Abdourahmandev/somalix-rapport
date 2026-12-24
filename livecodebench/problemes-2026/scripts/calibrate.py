"""Calibration: on the 2025 AtCoder problems (where hidden tests exist), how often does an answer that passes the
statement's samples also pass all hidden tests? Same filter as the 2026 set (multiple valid answers / no sample excluded).
Usage: python3 -I calibrate.py <lcb_run.py dir> <test6.jsonl> <generations.jsonl> <full resultats.json> <kenkoooo dir> <out.json>"""
import json, re, sys
sys.path.insert(0, sys.argv[1]); import lcb_run
DATA, GENS, FULL, K, OUT = sys.argv[2:7]
M = json.load(open(f"{K}/problem-models.json"))
def band(d): return None if d is None else "<400" if d < 400 else "400-1199" if d < 1200 else "1200-1999" if d < 2000 else ">=2000"
pat = re.compile(r"(multiple (solutions|answers|possible|such|valid|correct)|any of them|print any|output any|you may print|is accepted|are accepted|absolute or relative error|interactive)", re.I)
full = {r["question_id"]: r for r in json.load(open(FULL))}
gens = {}
for l in open(GENS):
    g = json.loads(l)
    if g.get("answer") or g["question_id"] not in gens: gens[g["question_id"]] = g
rows = [r for r in lcb_run.load(DATA) if r["platform"] == "atcoder"]
out = []
for r in rows:
    if pat.search(r["question_content"]) or r["n_public"] == 0: continue
    r2 = dict(r, tests=r["tests"][:r["n_public"]])
    s = lcb_run.evaluate_one(r2, lcb_run.extract(gens[r["question_id"]].get("answer")))
    out.append({"question_id": r["question_id"], "band": band(M.get(r["question_id"], {}).get("difficulty")),
                "samples_pass": s["pass"], "all_tests_pass": full[r["question_id"]]["pass"], "n_samples": r["n_public"]})
json.dump(out, open(OUT, "w"), indent=1)
def show(sel, name):
    sp = sum(x["samples_pass"] for x in sel); ap = sum(x["all_tests_pass"] for x in sel)
    false_ok = sum(1 for x in sel if x["samples_pass"] and not x["all_tests_pass"])
    print(f"{name:<11} {len(sel):>3} problèmes | exemples seuls: {sp:>3} ({100*sp/len(sel):5.1f} %) | tous les tests: {ap:>3} ({100*ap/len(sel):5.1f} %) | passent les exemples mais échouent aux tests cachés: {false_ok}")
show(out, "Total")
for b in ("<400", "400-1199", "1200-1999", ">=2000"): show([x for x in out if x["band"] == b], b)
