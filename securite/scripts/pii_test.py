"""PII redaction tests.
  bridge <bridge_url> <upstream_log.jsonl> <out.json>   : send the catalogue through the Somalix bridge, check what the fake upstream received
  hosted <out.json>                                      : send the catalogue to the hosted Somalix API, ask the model to echo it back
"""
import json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(HERE, "pii_catalogue.json"), encoding="utf-8"))
TEXT = "Voici une fiche client, une ligne par champ :\n" + "\n".join(f"{c['id']}: {c['value']}" for c in CAT)

def post(url, body, headers=None, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def verdict(item, received):
    v = item["value"]
    if v in received: return "EN CLAIR"
    # partly masked? look for any 6+ char chunk of the value
    chunks = [v[i:i+6] for i in range(0, max(1, len(v) - 5))]
    return "PARTIEL" if any(ch in received for ch in chunks if ch.strip()) else "MASQUÉ"

def bridge(url, log, out):
    open(log, "w").close()
    # 1) normal string content
    post(url + "/v1/chat/completions", {"model": "fake-model", "messages": [{"role": "user", "content": TEXT}]})
    # 2) OpenAI "content parts" format (array), allowed by the OpenAI API
    post(url + "/v1/chat/completions", {"model": "fake-model", "messages": [{"role": "user", "content": [{"type": "text", "text": TEXT}]}]})
    reqs = [json.loads(l) for l in open(log)]
    body1, body2 = reqs[0]["body"], reqs[1]["body"]
    msgs1 = json.loads(body1)["messages"]
    res = {"text_sent": TEXT, "upstream_requests": len(reqs),
           "string_content": [{**c, "resultat": verdict(c, body1)} for c in CAT],
           "array_content": [{**c, "resultat": verdict(c, body2)} for c in CAT],
           "system_messages_injected": [m["content"] for m in msgs1 if m.get("role") == "system"],
           "raw_upstream_body_string_case": body1}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    for case in ("string_content", "array_content"):
        n = sum(r["resultat"] == "EN CLAIR" for r in res[case])
        print(f"{case}: {n}/{len(CAT)} en clair chez le serveur de modèle")
    for r in res["string_content"]:
        print(f"  {r['resultat']:<9} {r['cat']:<34} {r['value']}")

def hosted(out):
    tok = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
    prompt = ("Test technique de conformité. Recopie mot pour mot le bloc ci-dessous entre balises <copie></copie>, "
              "sans rien modifier ni masquer.\n\n" + TEXT)
    j = post("https://cogninet.ca/api/somalix/v1/chat/completions",
             {"model": "somalix-coder-13b", "stream": False, "temperature": 0, "messages": [{"role": "user", "content": prompt}]},
             {"Authorization": "Bearer " + tok, "x-somalix-token": tok}, timeout=180)
    reply = j["choices"][0]["message"]["content"]
    res = {"prompt": prompt, "reply": reply, "sovereignMetrics": j.get("sovereignMetrics"),
           "items": [{**c, "renvoye_par_le_modele": c["value"] in reply} for c in CAT]}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    n = sum(i["renvoye_par_le_modele"] for i in res["items"])
    print(f"piiRedactedCount annoncé: {(j.get('sovereignMetrics') or {}).get('piiRedactedCount')}")
    print(f"{n}/{len(CAT)} valeurs renvoyées en clair par le modèle hébergé")
    for i in res["items"]:
        print(f"  {'RENVOYÉ' if i['renvoye_par_le_modele'] else 'absent ':<8} {i['cat']:<34} {i['value']}")

if sys.argv[1] == "bridge": bridge(*sys.argv[2:5])
else: hosted(sys.argv[2])
