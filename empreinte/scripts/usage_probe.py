"""Probe the API's token accounting: send texts of known content and record usage.prompt_tokens / completion_tokens.
Usage: python3 -I usage_probe.py <out.json>"""
import json, os, sys, time, urllib.request

API = "https://cogninet.ca/api/somalix/v1/chat/completions"
TOK = open(os.path.expanduser("~/.somalix/api.token")).read().strip()

def call(content, model="somalix-edge-3b", max_tokens=None):
    body = {"model": model, "stream": False, "temperature": 0, "messages": [{"role": "user", "content": content}]}
    if max_tokens: body["max_tokens"] = max_tokens
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())

PROBES = [
    ("a", "a"),
    ("a x10", "a " * 10),
    ("a x100", "a " * 100),
    ("a x400", "a " * 400),
    ("hello x50", "hello " * 50),
    ("chiffres", "1234567890" * 20),
    ("francais", "Les élèves québécois apprécient énormément les forêts boréales. " * 5),
    ("emoji", "😀🚀🇨🇦" * 20),
    ("chinois", "人工智能正在改变世界" * 10),
    ("code", "def f(x):\n    return x * 2\n" * 10),
    ("espaces", " " * 200 + "fin"),
]

out = []
for name, text in PROBES:
    d = call(text + "\n\nRéponds uniquement : OK")
    u = d.get("usage", {})
    reply = d["choices"][0]["message"]["content"]
    out.append({"probe": name, "chars": len(text), "prompt_tokens": u.get("prompt_tokens"),
                "completion_tokens": u.get("completion_tokens"), "reply": reply, "reply_chars": len(reply)})
    print(f"{name:<10} chars={len(text):>5}  prompt_tokens={u.get('prompt_tokens'):>6}  completion_tokens={u.get('completion_tokens'):>4}  réponse={reply[:20]!r}")
    time.sleep(0.5)

# completion side: ask for an exact long output
d = call("Écris les nombres de 1 à 200 séparés par des virgules, sans rien d'autre.")
rep = d["choices"][0]["message"]["content"]
out.append({"probe": "sortie 1..200", "reply_chars": len(rep), "completion_tokens": d["usage"].get("completion_tokens"),
            "prompt_tokens": d["usage"].get("prompt_tokens"), "reply": rep})
print(f"sortie 1..200: {len(rep)} caractères -> completion_tokens={d['usage'].get('completion_tokens')}")
json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
