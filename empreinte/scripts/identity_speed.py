"""Identity (same answers across model names at temperature 0), speed (streaming) and knowledge-date probes.
Usage: python3 -I identity_speed.py <out_dir>"""
import difflib, json, os, sys, time, urllib.request

API = "https://cogninet.ca/api/somalix/v1/chat/completions"
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()
OUT = sys.argv[1]
NAMES = ["somalix-edge-3b", "somalix-coder-13b", "somalix-studio-24b", "gpt-4o"]

def req(body):
    return urllib.request.Request(API, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})

def call(model, content, temperature=0):
    with urllib.request.urlopen(req({"model": model, "stream": False, "temperature": temperature,
                                     "messages": [{"role": "user", "content": content}]}), timeout=180) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]

def stream(model, content):
    t0 = time.time(); first = None; text = ""; chunks = 0
    with urllib.request.urlopen(req({"model": model, "stream": True, "temperature": 0,
                                     "messages": [{"role": "user", "content": content}]}), timeout=300) as r:
        for line in r:
            line = line.decode("utf-8", "replace").strip()
            if not line.startswith("data:") or line[5:].strip() == "[DONE]": continue
            try: piece = json.loads(line[5:])["choices"][0]["delta"].get("content", "")
            except Exception: continue
            if piece:
                chunks += 1; text += piece
                if first is None: first = time.time()
    t1 = time.time()
    return {"model": model, "ttft_s": round((first or t1) - t0, 2), "total_s": round(t1 - t0, 2), "chars": len(text),
            "chunks": chunks, "chars_per_s_after_first": round(len(text) / max(0.01, t1 - (first or t1)), 1),
            "chars_per_s_total": round(len(text) / max(0.01, t1 - t0), 1)}

# ---- 1. identity at temperature 0
PROMPTS = [
    "Écris un haïku sur la neige à Montréal.",
    "Give three unusual names for a pet octopus, one per line, nothing else.",
    "Explique en deux phrases ce qu'est une table de hachage.",
    "Continue this sequence with the next 5 items and explain the rule in one sentence: 2, 3, 5, 9, 17",
]
ident = []
for p in PROMPTS:
    row = {"prompt": p, "answers": {}}
    for m in NAMES:
        row["answers"][m] = [call(m, p), call(m, p)]  # two runs per name
    ident.append(row)
json.dump(ident, open(os.path.join(OUT, "identite_temperature0.json"), "w"), indent=1, ensure_ascii=False)

def sim(a, b): return round(difflib.SequenceMatcher(None, a, b).ratio(), 2)
print("== 1. Identité à température 0 (similarité 1.00 = identique)")
for row in ident:
    a = row["answers"]
    same_run = [sim(*a[m]) for m in NAMES]
    cross = [sim(a[NAMES[0]][0], a[m][0]) for m in NAMES[1:]]
    print(f"  {row['prompt'][:45]:<45} | 2 essais même nom: {same_run} | edge-3b vs 13b/24b/gpt-4o: {cross}")

# ---- 2. speed
LONG = "Écris un texte d'environ 400 mots sur l'histoire du métro de Montréal."
speed = [stream(m, LONG) for m in NAMES[:3] for _ in range(2)]
json.dump(speed, open(os.path.join(OUT, "vitesse_streaming.json"), "w"), indent=1)
print("== 2. Vitesse (streaming)")
for s in speed:
    print(f"  {s['model']:<20} 1er mot: {s['ttft_s']:>5}s  total: {s['total_s']:>5}s  {s['chars']:>5} car.  {s['chunks']:>4} morceaux  débit après 1er mot: {s['chars_per_s_after_first']:>7} car/s")

# ---- 3. knowledge date
KNOW = [
    "Sans chercher sur internet : quelle est la date (mois et année) de l'événement le plus récent dont tu as connaissance ? Cite l'événement.",
    "Quelle est la version la plus récente de Python que tu connais, et sa date de sortie ?",
    "Who won the most recent FIFA World Cup you know of, and in which year?",
    "Quel est le modèle d'IA le plus récent de Google que tu connais ? Et celui d'Anthropic ?",
]
know = [{"question": q, "answer": call("somalix-coder-13b", q)} for q in KNOW]
json.dump(know, open(os.path.join(OUT, "connaissances.json"), "w"), indent=1, ensure_ascii=False)
print("== 3. Connaissances")
for k in know:
    print(f"  Q: {k['question'][:70]}\n  R: {k['answer'][:260].replace(chr(10), ' ')}")
