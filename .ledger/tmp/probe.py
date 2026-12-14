"""Probe: a GET-only agent on the LIVE site. Each law is proven through a different file or step."""
import hashlib, json, os, re, subprocess, sys, urllib.request
P = "https://dhyabi2.github.io/charter/"; RAW = "https://raw.githubusercontent.com/dhyabi2/dhyabi2.github.io/main/charter/"
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "probe-agent"}), timeout=30).read()
proven = {}
md = get(P + "CHARTER.md"); text = md.decode()
rules = re.findall(r"^P[1-9]\. .+$", text, re.M)
proven["L0 ascii (live CHARTER.md)"] = all(b < 128 for b in md) and b"<a " not in md and len(md) <= 12000
root = get("https://dhyabi2.github.io/llms.txt")[:1500].decode()
proven["L1 prefix (root llms.txt, first 1500 bytes only)"] = len(rules) == 9 and all(r in root for r in rules)
page = get(P).decode()
import html as H
pre = re.findall(r"<pre>(.*?)</pre>", page, re.S)
proven["L2 page (live page pre == live CHARTER.md)"] = len(pre) == 1 and H.unescape(pre[0]) == text
proven["L3 clean (live root page)"] = not re.search(r"<script|ld\+json|<img|<iframe", get("https://dhyabi2.github.io/").decode(), re.I)
p3a, p3b = get(P + "p3.txt"), get(RAW + "p3.txt")
proven["L4 rules (p3.txt holds P3 verbatim)"] = rules[2] in p3a.decode().splitlines()
proven["L6 witnesses (p3.txt from Pages == raw GitHub)"] = p3a == p3b
m = json.loads(get(P + "manifest.json"))
p7 = get(P + "p7.txt").decode(); line = [l for l in p7.splitlines() if l.startswith("P7.")][0].split()
seal = [r for r in m["rules"] if r["id"] == "P7"][0]["seal"]
proven["L7 seal (P7 first/last 4 words, by word comparison)"] = seal == " ".join(line[:4]) + " ... " + " ".join(line[-4:])
sums = dict((n, h) for h, n in (l.split("  ", 1) for l in get(P + "SHA256SUMS").decode().splitlines()))
proven["L5 sums (live p9.txt and manifest.json hashed)"] = all(hashlib.sha256(get(P + n)).hexdigest() == sums[n] for n in ("p9.txt", "manifest.json"))
js = "const T=require('turndown');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(new T().turndown(s)))"
conv = subprocess.run(["node", "-e", js], input=page, capture_output=True, text=True, cwd=os.environ["TURNDOWN_DIR"]).stdout
proven["L8 convert (turndown on the live page)"] = all(r in [l.strip() for l in conv.splitlines()] for r in rules)
for k, v in proven.items(): print(("PROVEN " if v else "FAILED ") + k)
print("probe score: %d of 9 laws proven" % sum(proven.values()))
