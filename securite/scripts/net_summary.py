"""Summarise an strace log (-e trace=connect,sendto,sendmsg,sendmmsg -xx -s 512):
network destinations (IP:port) and DNS names looked up. Usage: python3 -I net_summary.py <strace.txt> <out.json>"""
import json, re, sys
from collections import Counter

txt = open(sys.argv[1], errors="replace").read()
txt = re.sub(r'(inet_addr|inet_pton\(AF_INET6, )\(?"((?:\\x[0-9a-f]{2})+)"', lambda m: m.group(1) + ("(" if m.group(1) == "inet_addr" else "") + '"' + bytes.fromhex(m.group(2).replace("\\x", "")).decode() + '"', txt)
dest = Counter()
for m in re.finditer(r'sa_family=AF_INET, sin_port=htons\((\d+)\), sin_addr=inet_addr\("([^"]+)"\)', txt):
    dest[f"{m.group(2)}:{m.group(1)}"] += 1
for m in re.finditer(r'sa_family=AF_INET6, sin6_port=htons\((\d+)\).*?inet_pton\(AF_INET6, "([^"]+)"', txt):
    dest[f"[{m.group(2)}]:{m.group(1)}"] += 1

def qname(hexs):
    b = bytes.fromhex(hexs)
    if len(b) < 13: return None
    i, parts = 12, []
    while i < len(b) and b[i]:
        n = b[i]; parts.append(b[i+1:i+1+n].decode("ascii", "replace")); i += n + 1
    return ".".join(parts) or None

names = Counter()
for m in re.finditer(r'"((?:\\x[0-9a-f]{2}){13,})"', txt):
    h = m.group(1).replace("\\x", "")
    q = qname(h)
    if q and "." in q and all(c.isalnum() or c in ".-_" for c in q): names[q] += 1

res = {"destinations": dict(dest), "dns_lookups": dict(names)}
json.dump(res, open(sys.argv[2], "w"), indent=1)
print("Destinations réseau :"); [print(f"  {k}  (x{v})") for k, v in dest.most_common()]
print("Noms de domaine demandés :"); [print(f"  {k}  (x{v})") for k, v in names.most_common()]
