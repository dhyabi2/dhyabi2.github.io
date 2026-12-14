#!/usr/bin/env python3
"""check_charter.py - the oracles for the Open Agent Charter laws. Each subcommand prints OK <law> or FAIL <why>
and exits 0 / 1. Standard library only. Run from the repo root:

    python3 tools/check_charter.py ascii|prefix|page|clean|rules|seals|sums|live|all
"""
import hashlib, html, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "charter")
RULE = re.compile(r"^P([1-9])\. .+$", re.M)
PREFIX_BYTES = 1500
MAX_CHARTER = 12000
MAX_RULE_FILE = 700
MAX_PAGE_OVERHEAD = 1500
PAGES = "https://dhyabi2.github.io/charter/"
RAW = "https://raw.githubusercontent.com/dhyabi2/dhyabi2.github.io/main/charter/"


def read(name, binary=False):
    with open(os.path.join(C, name), "rb") as f:
        b = f.read()
    return b if binary else b.decode("utf-8")


def rules(text):
    return [m.group(0) for m in RULE.finditer(text)]


def fail(msg):
    print("FAIL " + msg)
    sys.exit(1)


def pre_text(page):
    m = re.findall(r"<pre>(.*?)</pre>", page, re.S)
    if len(m) != 1:
        fail("index.html must hold exactly one <pre>, found %d" % len(m))
    return html.unescape(m[0])


def visible(page):
    page = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", page, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", page))


def ascii_():
    b = read("CHARTER.md", True)
    bad = [i for i, x in enumerate(b) if x > 127]
    if bad:
        fail("CHARTER.md has %d non-ASCII bytes (first at %d)" % (len(bad), bad[0]))
    if re.search(rb"<[a-zA-Z/!][^>]*>", b):
        fail("CHARTER.md contains an HTML tag")
    if len(b) > MAX_CHARTER:
        fail("CHARTER.md is %d bytes > %d" % (len(b), MAX_CHARTER))
    print("OK ascii: %d bytes, ASCII, no HTML" % len(b))


def prefix():
    text = read("CHARTER.md")
    want = rules(text)
    if len(want) != 9 or [r[1] for r in want] != [str(i) for i in range(1, 10)]:
        fail("CHARTER.md must hold rule lines P1..P9 in order, found %d" % len(want))
    sources = {"CHARTER.md": text, "index.html visible text": visible(read("index.html")),
               "charter/llms.txt": read("llms.txt"), "llms.txt (root)": open(os.path.join(ROOT, "llms.txt")).read(),
               "QUICK-REF.md": read("QUICK-REF.md")}
    for name, t in sources.items():
        head = t.encode("utf-8")[:PREFIX_BYTES].decode("utf-8", "ignore")
        for r in want:
            if r not in head:
                fail("%s: rule %s is not within the first %d bytes" % (name, r[:3], PREFIX_BYTES))
    print("OK prefix: all 9 rules within the first %d bytes of %d files" % (PREFIX_BYTES, len(sources)))


def page():
    p = read("index.html")
    body = pre_text(p)
    if body != read("CHARTER.md"):
        fail("index.html <pre> text differs from CHARTER.md")
    home = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    if pre_text(home) != read("CHARTER.md"):
        fail("the home page (root index.html) is not the charter page")
    over = len(p.encode()) - len(read("CHARTER.md", True))
    if over > MAX_PAGE_OVERHEAD:
        fail("index.html adds %d bytes over CHARTER.md (> %d)" % (over, MAX_PAGE_OVERHEAD))
    print("OK page: <pre> equals CHARTER.md; overhead %d bytes" % over)


def clean():
    for name in ("index.html", os.path.join("..", "index.html")):
        p = read(name)
        if re.search(r"<script|ld\+json|<iframe|<img|<link[^>]+stylesheet|@import|url\(", p, re.I):
            fail("%s loads a script, image, frame, JSON-LD or external style" % name)
        if re.search(r'(?:src|href)="https?://(?!dhyabi2\.github\.io)', p) and name == "index.html":
            fail("%s links an outside resource in src/href" % name)
    print("OK clean: no script, JSON-LD, image, frame or external style")


def rules_():
    text = read("CHARTER.md")
    lines = set(text.splitlines())
    for r in rules(text):
        n = r[1]
        b = read("p%s.txt" % n, True)
        if len(b) > MAX_RULE_FILE:
            fail("p%s.txt is %d bytes > %d" % (n, len(b), MAX_RULE_FILE))
        own = rules(b.decode())
        if len(own) != 1 or own[0] != r or own[0] not in lines:
            fail("p%s.txt must hold exactly rule P%s as written in CHARTER.md" % (n, n))
    print("OK rules: p1..p9.txt each hold their rule verbatim, <= %d bytes" % MAX_RULE_FILE)


def seal_of(rule):
    w = rule.split()
    return " ".join(w[:4]) + " ... " + " ".join(w[-4:])


def seals():
    m = json.loads(read("manifest.json"))
    text = read("CHARTER.md")
    got = {x["id"]: x for x in m.get("rules", [])}
    for r in rules(text):
        rid = "P" + r[1]
        e = got.get(rid)
        if not e or e.get("seal") != seal_of(r) or e.get("text") != r:
            fail("manifest.json rule %s: text or seal does not match CHARTER.md" % rid)
        if e.get("witnesses") != [PAGES + "p%s.txt" % r[1], RAW + "p%s.txt" % r[1]]:
            fail("manifest.json rule %s: witnesses must be Pages + raw GitHub" % rid)
    if m.get("witnesses") != [PAGES + "CHARTER.md", RAW + "CHARTER.md"]:
        fail("manifest.json: CHARTER.md witnesses must be Pages + raw GitHub")
    print("OK seals: 9 rules with text, seal and two witnesses")


def published():
    return sorted(f for f in os.listdir(C) if f.endswith((".md", ".txt", ".json", ".html")))


def sums():
    lines = read("SHA256SUMS").splitlines()
    listed = {}
    for ln in lines:
        h, name = ln.split("  ", 1)
        listed[name] = h
    want = published()
    if sorted(listed) != want:
        fail("SHA256SUMS lists %s, files are %s" % (sorted(listed), want))
    for name, h in listed.items():
        if hashlib.sha256(read(name, True)).hexdigest() != h:
            fail("SHA256SUMS: %s does not match" % name)
    print("OK sums: %d files match SHA256SUMS" % len(listed))


def live():
    for name in ["CHARTER.md", "SHA256SUMS", "manifest.json"] + ["p%d.txt" % i for i in range(1, 10)]:
        local = read(name, True)
        for base in (PAGES, RAW):
            req = urllib.request.Request(base + name, headers={"User-Agent": "charter-check", "Cache-Control": "no-cache"})
            try:
                got = urllib.request.urlopen(req, timeout=30).read()
            except Exception as e:
                fail("%s%s: %s" % (base, name, e))
            if got != local:
                fail("%s%s differs from the local file" % (base, name))
    print("OK live: 12 files identical on both witnesses")


def converted(page_html):
    """The page as three common HTML-to-text converters render it (html2text, markdownify, turndown)."""
    import subprocess
    out = {}
    try:
        import html2text
        h = html2text.HTML2Text(); h.body_width = 0
        out["html2text"] = h.handle(page_html)
    except ImportError:
        fail("html2text not installed")
    try:
        from markdownify import markdownify
        out["markdownify"] = markdownify(page_html)
    except ImportError:
        fail("markdownify not installed")
    node = os.environ.get("TURNDOWN_DIR")
    if not node:
        fail("set TURNDOWN_DIR to a folder with node_modules/turndown")
    js = "const T=require('turndown');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(new T().turndown(s)))"
    r = subprocess.run(["node", "-e", js], input=page_html, capture_output=True, text=True, cwd=node)
    if r.returncode:
        fail("turndown: " + r.stderr[:200])
    out["turndown"] = r.stdout
    return out


def convert():
    want = rules(read("CHARTER.md"))
    for name, text in converted(read("index.html")).items():
        lines = [ln.strip() for ln in text.splitlines()]
        missing = [r[:3] for r in want if r not in lines]
        if missing:
            fail("%s: rules not kept verbatim as lines: %s" % (name, missing))
    print("OK convert: all 9 rules survive html2text, markdownify and turndown verbatim")


CMDS = {"convert": convert, "ascii": ascii_, "prefix": prefix, "page": page, "clean": clean, "rules": rules_, "seals": seals,
        "sums": sums, "live": live}

if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    for w in (list(CMDS)[:-1] if which == ["all"] else which):
        CMDS[w]()
