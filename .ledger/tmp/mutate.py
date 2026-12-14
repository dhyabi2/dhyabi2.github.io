"""Manual mutation testing: each mutant breaks one law in a scratch copy; the law's oracle must then FAIL."""
import os, shutil, subprocess, tempfile, re
SRC = os.getcwd()
def run(tmp, law):
    return subprocess.run(["python3", "tools/check_charter.py", law], cwd=tmp, capture_output=True, text=True)
def sub(path, a, b, count=1):
    s = open(path, encoding="utf-8").read(); assert a in s, (path, a[:40]); open(path, "w", encoding="utf-8").write(s.replace(a, b, count))
def rebuild(t): subprocess.run(["python3", "tools/build_charter.py"], cwd=t, capture_output=True)
M = [
 ("L0 ascii", "ascii", lambda t: (sub(t+"/charter/CHARTER.md", "P2. No hidden", "P2. No — hidden"), rebuild(t))),
 ("L0 ascii (html)", "ascii", lambda t: (sub(t+"/charter/CHARTER.md", "1. WHAT THIS IS", '<a id="x"></a>1. WHAT THIS IS'), rebuild(t))),
 ("L1 prefix", "prefix", lambda t: (sub(t+"/charter/CHARTER.md", "OPEN AGENT CHARTER 1.1 - nine rules for AI agents that handle money\n", "OPEN AGENT CHARTER 1.1 - nine rules for AI agents that handle money\n" + "Preamble text that pushes the rules down. " * 40 + "\n"), rebuild(t))),
 ("L1 prefix (llms)", "prefix", lambda t: sub(t+"/llms.txt", "P9.", "P0.")),
 ("L2 page", "page", lambda t: sub(t+"/charter/index.html", "P5. No self-override", "P5. No self override")),
 ("L2 page (bloat)", "page", lambda t: sub(t+"/charter/index.html", "<style>", "<style>" + "/*pad*/" * 300)),
 ("L3 clean", "clean", lambda t: sub(t+"/charter/index.html", "</head>", "<script>1</script></head>")),
 ("L3 clean (root)", "clean", lambda t: sub(t+"/index.html", "</head>", '<script type="application/ld+json">{}</script></head>')),
 ("L4 rules", "rules", lambda t: sub(t+"/charter/p7.txt", "never deceive", "rarely deceive")),
 ("L4 rules (size)", "rules", lambda t: sub(t+"/charter/p1.txt", "All rules:", "x" * 400 + "\nAll rules:")),
 ("L7 seals", "seals", lambda t: sub(t+"/charter/manifest.json", '"seal": "P3. The stop is', '"seal": "P3. The stop was')),
 ("L7 seals (witness)", "seals", lambda t: sub(t+"/charter/manifest.json", "raw.githubusercontent.com/dhyabi2/dhyabi2.github.io/main/charter/p4.txt", "example.com/p4.txt")),
 ("L5 sums", "sums", lambda t: sub(t+"/charter/p2.txt", "Witness 1", "Witness one")),
 ("L5 sums (missing)", "sums", lambda t: os.remove(t+"/charter/p9.txt")),
]
out = []
for name, law, mut in M:
    t = tempfile.mkdtemp(); shutil.copytree(SRC, t, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git"))
    before = run(t, law).returncode
    mut(t); r = run(t, law)
    caught = before == 0 and r.returncode != 0
    out.append("%-22s base=%s mutant=%s %s | %s" % (name, "OK" if before == 0 else "FAIL", "FAIL" if r.returncode else "OK", "CAUGHT" if caught else "SURVIVED", (r.stdout + r.stderr).strip()[:110]))
    shutil.rmtree(t)
print("\n".join(out)); print("caught %d of %d" % (sum("CAUGHT" in x for x in out), len(out)))
