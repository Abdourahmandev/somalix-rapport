"""Counter-test for the context window: hide 7 copies of a rare sentence across ~400k tokens of filler and ask
how many there are and which file number comes right before each. Retrieval of one passage cannot answer this.
Usage: python3 -I context_count.py <out.json>"""
import json, os, random, sys, time, urllib.request

random.seed(7)
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
S = ["Le comité", "La ville", "Un ingénieur", "La société"]
V = ["a examiné", "a publié", "a reporté", "a financé"]
O = ["le budget annuel", "un rapport détaillé", "le plan de transport", "un projet pilote"]

def filler(n):
    out, size = [], 0
    while size < n:
        s = f"{random.choice(S)} {random.choice(V)} {random.choice(O)} (dossier {random.randint(1000, 99999)}). "
        out.append(s); size += len(s)
    return out

sent = filler(1_600_000)
K, marker = 7, "Un flamant rose a traversé la rue Saint-Denis. "
for p in reversed(sorted(random.sample(range(len(sent)), K))): sent.insert(p, marker)
before = [sent[i - 1].split("dossier ")[1].split(")")[0] for i, s in enumerate(sent) if s == marker]
prompt = ("".join(sent) + "\n\nQuestion : combien de fois exactement la phrase « Un flamant rose a traversé la rue Saint-Denis. » "
          "apparaît-elle dans le texte ci-dessus ? Donne aussi, pour chaque apparition, le numéro du dossier mentionné juste avant elle. "
          "Réponds au format : NOMBRE puis la liste.")
body = json.dumps({"model": "somalix-coder-13b", "stream": False, "temperature": 0, "messages": [{"role": "user", "content": prompt}]}).encode()
t0 = time.time()
req = urllib.request.Request("https://cogninet.ca/api/somalix/v1/chat/completions", data=body,
                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})
with urllib.request.urlopen(req, timeout=600) as r:
    hdr = {k: v for k, v in r.headers.items() if k.lower().startswith("x-somalix")}
    d = json.loads(r.read())
ans = d["choices"][0]["message"]["content"]
res = {"approx_tokens": len(prompt) // 4, "request_bytes": len(body), "expected_count": K, "expected_dossiers": before,
       "answer": ans, "dossiers_found": [b for b in before if b in ans], "seconds": round(time.time() - t0, 1),
       "usage": d.get("usage"), "somalix_headers": hdr}
json.dump(res, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print(f"attendu {K} : {before}\nréponse : {ans[:400]}\ndossiers retrouvés : {len(res['dossiers_found'])}/{K}")
