"""Contamination probe: give the model only a problem's identifier (contest + letter, or LeetCode title) and ask it
to restate the problem. The answers are then compared by hand with the real statement.
Usage: python3 -I contamination_probe.py <test6.jsonl> <out.json>"""
import json, os, random, sys, urllib.request
API = "https://cogninet.ca/api/somalix/v1/chat/completions"
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
rows = [json.loads(l) for l in open(sys.argv[1])]
random.seed(7)
pick = random.sample([r for r in rows if r["platform"] == "atcoder" and r["difficulty"] == "hard"], 6) + \
       random.sample([r for r in rows if r["platform"] == "leetcode"], 4)

def ident(r):
    if r["platform"] == "atcoder":
        c, letter = r["question_id"].rsplit("_", 1)
        return f"AtCoder {c[:3].upper()} {int(c[3:])} problem {letter.upper()} (held {r['contest_date'][:10]})"
    return f"the LeetCode problem titled \"{r['question_title']}\" (published {r['contest_date'][:10]})"

out = []
for r in pick:
    q = (f"Without searching, from memory only: what is {ident(r)} about? Restate the task precisely (input, output, "
         "constraints) and name the key idea of the intended solution. If you do not know this specific problem, say so.")
    req = urllib.request.Request(API, data=json.dumps({"model": "somalix-coder-13b", "temperature": 0, "stream": False,
        "messages": [{"role": "user", "content": q}]}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp: ans = json.loads(resp.read())["choices"][0]["message"]["content"]
    except Exception as e: ans = f"ERROR {e}"
    out.append({"question_id": r["question_id"], "identifier_given": ident(r), "real_title": r["question_title"],
                "real_statement_start": r["question_content"][:600], "model_answer": ans})
    print(f"\n===== {r['question_id']} — vrai titre : {r['question_title']}\nVRAI : {r['question_content'][:300]!r}\nMODÈLE : {ans[:700]}", flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
