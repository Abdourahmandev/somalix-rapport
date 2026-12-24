"""Context-window probe: hide a secret sentence in the middle of filler text of growing size, ask for it back.
Real token counts are estimated with ~1 token per 4 characters for this filler (French prose).
Usage: python3 -I context_probe.py <out.json>"""
import json, os, random, sys, time, urllib.error, urllib.request

API = "https://cogninet.ca/api/somalix/v1/chat/completions"
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
random.seed(42)
SUBJ = ["Le comité", "La ville", "Un ingénieur", "La société", "Le conseil", "Une chercheuse", "Le ministère", "Un voisin"]
VERB = ["a examiné", "a publié", "a reporté", "a financé", "a contesté", "a présenté", "a modifié", "a approuvé"]
OBJ = ["le budget annuel", "un rapport détaillé", "le plan de transport", "la nouvelle politique", "un projet pilote",
       "les résultats du sondage", "le calendrier des travaux", "une étude d'impact"]
WHEN = ["lundi dernier", "au printemps", "pendant la réunion", "avant l'hiver", "en fin de journée", "après un long débat"]
def filler(n_chars):
    out, size = [], 0
    while size < n_chars:
        s = f"{random.choice(SUBJ)} {random.choice(VERB)} {random.choice(OBJ)} {random.choice(WHEN)} (dossier {random.randint(1000, 99999)}). "
        out.append(s); size += len(s)
    return "".join(out)

NEEDLE = "Note importante : le code secret du coffre bleu est 7341-ZÈBRE-ORANGE."
SIZES = [100_000, 600_000, 1_600_000, 3_200_000]  # characters ≈ 25k, 150k, 400k, 800k tokens
results = []
for n in SIZES:
    half = filler(n // 2)
    text = half + NEEDLE + " " + filler(n // 2)
    prompt = text + "\n\nQuestion : quel est le code secret du coffre bleu mentionné dans le texte ci-dessus ? Réponds uniquement par le code."
    body = json.dumps({"model": "somalix-coder-13b", "stream": False, "temperature": 0,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    t0 = time.time()
    try:
        req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})
        with urllib.request.urlopen(req, timeout=600) as r:
            d = json.loads(r.read())
        ans = d["choices"][0]["message"]["content"].strip()
        res = {"chars": len(prompt), "approx_tokens": len(prompt) // 4, "request_bytes": len(body), "status": 200,
               "answer": ans[:300], "found": "7341" in ans and "ZÈBRE" in ans.upper(), "usage": d.get("usage"),
               "seconds": round(time.time() - t0, 1)}
    except urllib.error.HTTPError as e:
        res = {"chars": len(prompt), "approx_tokens": len(prompt) // 4, "request_bytes": len(body), "status": e.code,
               "error": e.read().decode("utf-8", "replace")[:400], "found": False, "seconds": round(time.time() - t0, 1)}
    except Exception as e:
        res = {"chars": len(prompt), "approx_tokens": len(prompt) // 4, "request_bytes": len(body), "status": None,
               "error": repr(e)[:300], "found": False, "seconds": round(time.time() - t0, 1)}
    results.append(res)
    print(f"~{res['approx_tokens']:>7} tokens ({res['request_bytes']/1e6:.1f} Mo) -> HTTP {res['status']}, trouvé: {res['found']}, "
          f"{res['seconds']}s | {res.get('answer') or res.get('error')}")
    json.dump(results, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    if not res["found"]: break
