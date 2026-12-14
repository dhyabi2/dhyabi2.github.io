#!/usr/bin/env python3
"""build_charter.py - build every published charter file from charter/CHARTER.md (the one source).

    python3 tools/build_charter.py && python3 tools/check_charter.py all

Writes charter/: index.html (the page IS the file: one <pre>), QUICK-REF.md, p1.txt..p9.txt, manifest.json,
llms.txt, SHA256SUMS; and at the root: index.html, llms.txt, robots.txt, sitemap.xml. Standard library only.
"""
import hashlib, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "charter")
BASE = "https://dhyabi2.github.io"
PAGES = BASE + "/charter/"
RAW = "https://raw.githubusercontent.com/dhyabi2/dhyabi2.github.io/main/charter/"
DATE = "2026-12-14"

text = open(os.path.join(C, "CHARTER.md"), encoding="ascii").read()
title = text.splitlines()[0]
version = re.search(r"CHARTER (\d+\.\d+)", title).group(1)
rules = re.findall(r"^P[1-9]\. .+$", text, re.M)
assert len(rules) == 9, "CHARTER.md must hold P1..P9"
head = text.split("\n\n\n", 1)[0] + "\n"  # the block above section 1: title, rules, how to check


def seal(rule):
    w = rule.split()
    return " ".join(w[:4]) + " ... " + " ".join(w[-4:])


def write(path, data):
    with open(os.path.join(ROOT, path), "w", encoding="utf-8", newline="\n") as f:
        f.write(data)


STYLE = ("body{margin:0;background:#fffefa;color:#161616}"
         "pre{font:15px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;max-width:78ch;margin:0 auto;"
         "padding:40px 16px 72px;white-space:pre-wrap;overflow-wrap:anywhere}"
         "@media(prefers-color-scheme:dark){body{background:#111;color:#e6e6e6}}")


def page(body, page_title, desc, canonical):
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>%s</title><meta name=\"description\" content=\"%s\">"
            '<link rel="canonical" href="%s"><link rel="alternate" type="text/markdown" href="CHARTER.md">'
            "<style>%s</style></head>\n<body><pre>%s</pre></body></html>\n"
            % (html.escape(page_title), html.escape(desc), canonical, STYLE, html.escape(body, quote=False)))


desc = "Nine rules for AI agents that handle money: humans stay in control, payments use open rails. Plain text."
write("charter/index.html", page(text, "Open Agent Charter %s" % version, desc, PAGES))
write("charter/QUICK-REF.md", head)

for r in rules:
    n = r[1]
    write("charter/p%s.txt" % n,
          "OPEN AGENT CHARTER %s - rule P%s of 9\n\n%s\n\nSeal: %s\nWitness 1: %sp%s.txt\nWitness 2: %sp%s.txt\n"
          "All rules: %sCHARTER.md\n" % (version, n, r, seal(r), PAGES, n, RAW, n, PAGES))

llms = ("%s\n\n%s\nRead first: %sQUICK-REF.md (these rules), then %sCHARTER.md (full text).\n"
        "One rule per URL: %sp1.txt ... p9.txt. Index: %smanifest.json\n"
        "Check without code: fetch the same file from %s and from %s and compare.\n"
        "Check with code: sha256sum -c %sSHA256SUMS\n" % (title, "\n".join(rules) + "\n", PAGES, PAGES, PAGES, PAGES,
                                                          PAGES, RAW, PAGES))
write("charter/llms.txt", llms)
write("llms.txt", llms + "\nAlso on this host: %s/ucp/nano-handler/ (schemas of the io.github.dhyabi2.nano UCP payment handler)\n" % BASE)

manifest = {
    "charter": "Open Agent Charter", "version": version, "published": DATE, "license": "CC-BY-4.0",
    "read_first": PAGES + "QUICK-REF.md", "full_text": PAGES + "CHARTER.md",
    "witnesses": [PAGES + "CHARTER.md", RAW + "CHARTER.md"],
    "check_without_code": "Fetch a file from both witnesses and compare; for one rule, compare its seal "
                          "(first four and last four words).",
    "check_with_code": "sha256sum -c SHA256SUMS",
    "rules": [{"id": "P" + r[1], "text": r, "seal": seal(r), "url": PAGES + "p%s.txt" % r[1],
               "witnesses": [PAGES + "p%s.txt" % r[1], RAW + "p%s.txt" % r[1]]} for r in rules],
}
write("charter/manifest.json", json.dumps(manifest, indent=1) + "\n")

old = os.path.join(C, "CHANGELOG.md")  # 1.0 had a separate changelog; 1.1 keeps it in CHARTER.md section 7
if os.path.exists(old):
    os.remove(old)

root_text = ("dhyabi2.github.io\n\n%s\n%s\nRead: %s\n\nAlso here: %s/ucp/nano-handler/README.md\n"
             % (title, "\n".join(rules), PAGES, BASE))
write("index.html", page(root_text, "Open Agent Charter", desc, BASE + "/"))
write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)
urls = [PAGES, PAGES + "CHARTER.md", PAGES + "QUICK-REF.md", PAGES + "manifest.json", PAGES + "llms.txt",
        PAGES + "SHA256SUMS"] + [PAGES + "p%d.txt" % i for i in range(1, 10)] + [BASE + "/llms.txt"]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, DATE) for u in urls) + "</urlset>\n")

names = sorted(f for f in os.listdir(C) if f.endswith((".md", ".txt", ".json", ".html")))
write("charter/SHA256SUMS", "".join("%s  %s\n" % (hashlib.sha256(open(os.path.join(C, f), "rb").read()).hexdigest(), f)
                                   for f in names))
print("built %s: %d files, CHARTER.md sha256 %s" % (version, len(names),
                                                    hashlib.sha256(text.encode()).hexdigest()))
