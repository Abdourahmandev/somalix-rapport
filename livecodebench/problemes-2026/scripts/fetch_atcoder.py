"""Build a LiveCodeBench-style problem file from AtCoder problems published after a date.
Picks problems with the same difficulty-band counts as the AtCoder part of a reference results file, fetches the English
statement and the sample tests from atcoder.jp (one page every 2 s), writes JSONL in LiveCodeBench's schema
(public_test_cases = samples, private_test_cases = []).
Usage: python3 -I fetch_atcoder.py <kenkoooo_dir> <reference_resultats.json> <out.jsonl> [since=2026-04-01] [seed=2026]"""
import datetime, html, json, os, random, re, sys, time, urllib.request
from html.parser import HTMLParser

K, REF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SINCE = sys.argv[4] if len(sys.argv) > 4 else "2026-04-01"
SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 2026
CACHE = os.path.join(os.path.dirname(os.path.abspath(OUT)), "pages"); os.makedirs(CACHE, exist_ok=True)

def band(d):
    if d is None: return None
    return "<400" if d < 400 else "400-1199" if d < 1200 else "1200-1999" if d < 2000 else ">=2000"

C = {c["id"]: c for c in json.load(open(f"{K}/contests.json"))}
P = {p["id"]: p for p in json.load(open(f"{K}/problems.json"))}
M = json.load(open(f"{K}/problem-models.json"))
ref = [r for r in json.load(open(REF)) if r["platform"] == "atcoder"]
want = {}
for r in ref:
    b = band(M.get(r["question_id"], {}).get("difficulty")); want[b] = want.get(b, 0) + 1
cut = datetime.datetime.fromisoformat(SINCE).replace(tzinfo=datetime.UTC).timestamp()
pool = {}
for p in P.values():
    c = C.get(p["contest_id"])
    if not c or c["start_epoch_second"] < cut or p["contest_id"][:3] not in ("abc", "arc", "agc"): continue
    b = band(M.get(p["id"], {}).get("difficulty"))
    if b: pool.setdefault(b, []).append(p)
rnd = random.Random(SEED)
chosen = []
for b, n in want.items():
    if b is None: continue
    cand = sorted(pool.get(b, []), key=lambda p: p["id"])
    chosen += rnd.sample(cand, min(n, len(cand)))
print("répartition voulue:", want, "| choisis:", len(chosen), flush=True)

class Text(HTMLParser):
    """Turns the English part of an AtCoder task page into plain text, LiveCodeBench-style."""
    def __init__(self):
        super().__init__(); self.out = []; self.depth = 0; self.in_en = False; self.skip = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "span" and a.get("class") == "lang-en": self.in_en = True; self.depth = 0
        if not self.in_en: return
        if tag == "span": self.depth += 1
        if tag in ("h3",): self.out.append("\n\n")
        if tag in ("p", "div", "section", "pre", "br"): self.out.append("\n")
        if tag == "li": self.out.append("\n- ")
    def handle_endtag(self, tag):
        if not self.in_en: return
        if tag == "span":
            self.depth -= 1
            if self.depth <= 0: self.in_en = False
        if tag in ("h3", "p", "pre", "li"): self.out.append("\n")
    def handle_data(self, data):
        if self.in_en: self.out.append(data)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (benchmark script)", "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read().decode("utf-8", "replace")

rows = []
for p in sorted(chosen, key=lambda p: p["id"]):
    url = f"https://atcoder.jp/contests/{p['contest_id']}/tasks/{p['id']}"
    cache = os.path.join(CACHE, p["id"] + ".html")
    fetched = False
    if os.path.exists(cache): page = open(cache, encoding="utf-8").read()
    else:
        try: page = fetch(url); open(cache, "w", encoding="utf-8").write(page); fetched = True
        except Exception as e:
            print("  échec", p["id"], e, flush=True); time.sleep(2); continue
    t = Text(); t.feed(page)
    text = html.unescape("".join(t.out))
    text = re.sub(r"[ \t]+\n", "\n", text); text = re.sub(r"\n{3,}", "\n\n", text).strip()
    # samples: <h3>Sample Input k</h3><pre>...</pre> and <h3>Sample Output k</h3><pre>...</pre> (English part)
    clean = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s))
    ins = {int(k): clean(v) for k, v in re.findall(r"<h3>Sample Input (\d+)</h3>\s*<pre>(.*?)</pre>", page, re.S)}
    outs = {int(k): clean(v) for k, v in re.findall(r"<h3>Sample Output (\d+)</h3>\s*<pre>(.*?)</pre>", page, re.S)}
    tests = [{"input": ins[k], "output": outs[k], "testtype": "stdin"} for k in sorted(ins) if k in outs]
    # statement for the model: everything before the first "Sample Input"
    content = text.split("Sample Input")[0].strip()
    content = re.sub(r"^Problem Statement\s*", "", content)
    content += "".join(f"\n\nSample Input {k + 1}\n\n{t_['input']}\n\nSample Output {k + 1}\n\n{t_['output']}" for k, t_ in enumerate(tests))
    m = re.search(r"Time Limit: ([\d.]+) sec", page)
    d = M.get(p["id"], {}).get("difficulty")
    rows.append({"question_title": p["title"].split(". ", 1)[-1], "question_content": content, "platform": "atcoder",
                 "question_id": p["id"], "contest_id": p["contest_id"],
                 "contest_date": datetime.datetime.fromtimestamp(C[p["contest_id"]]["start_epoch_second"], datetime.UTC).isoformat()[:19],
                 "starter_code": "", "difficulty": band(d), "atcoder_problems_rating": d,
                 "time_limit_seconds": float(m.group(1)) if m else None, "url": url,
                 "public_test_cases": json.dumps(tests), "private_test_cases": "[]", "metadata": "{}"})
    print(f"  {p['id']:<10} {band(d):<10} {len(tests)} exemples  {len(content)} car.", flush=True)
    if fetched: time.sleep(2)
with open(OUT, "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "problèmes écrits dans", OUT)
