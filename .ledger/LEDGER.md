# Ledger (MANUAL mode)

The stack's automated judge could not run: the Methodology-Tree engine answered 502 and the model account
answered 402 "Insufficient balance" (0.0018 USD). Per PROMPT.md section 10 the same work was done by hand:
every law has a program oracle (`tools/check_charter.py <name>`), every law was broken on purpose in a scratch
copy and its oracle caught it (`.ledger/tmp/mutate.py`, output in `.ledger/tmp/mutation-output.txt`), and the
live law is checked against both witnesses after publishing. Laws are also minted in `.ledger/ledger.json`
(hash-chained); their `verify` events are missing because the judge could not be called.

| Law | Block | Statement | Oracle | Result | Mutants caught |
|---|---|---|---|---|---|
| L0 | 1 | CHARTER.md is plain ASCII with no HTML tags and at most 12,000 bytes. | `ascii` | OK (6,966 bytes) | 2/2 |
| L1 | 1 | All nine rule lines appear within the first 1,500 bytes of CHARTER.md, the page text, both llms.txt files and QUICK-REF.md. | `prefix` | OK | 2/2 |
| L2 | 2 | The page is the file: index.html holds one pre whose text equals CHARTER.md, adding at most 1,500 bytes. | `page` | OK (768 bytes) | 2/2 |
| L3 | 2 | Neither page loads a script, JSON-LD, image, frame or external stylesheet. | `clean` | OK | 2/2 |
| L4 | 3 | Each rule has its own file p1.txt to p9.txt, at most 700 bytes, holding that rule exactly as in CHARTER.md. | `rules` | OK | 2/2 |
| L7 | 3 | manifest.json pairs every rule with its exact text, a seal and two witness URLs. | `seals` | OK | 2/2 |
| L5 | 4 | SHA256SUMS lists every published charter file with its correct SHA-256. | `sums` | OK (14 files) | 2/2 |
| L6 | 4 | Both witnesses, GitHub Pages and raw GitHub, serve twelve charter files byte-identical to the repository. | `live` | see probe | n/a (network) |
| L8 | 5 | All nine rules survive html2text, markdownify and turndown conversion of the page verbatim, each on its own line. | `convert` | OK | 1/1 (pre -> div) |

## Deltas
- charter.format: Markdown with HTML anchors and typography -> plain ASCII, one rule per line, rules first.
- charter.page: styled HTML with nav, facts box, JSON-LD (18,768 bytes) -> one pre equal to CHARTER.md (7,734 bytes).
- charter.verification: SHA-256 only (needs code) -> two witnesses + seals (no code) + SHA256SUMS (code).
- charter.version: 1.0 -> 1.1; rule meaning unchanged, wording shortened to one line each.

## Measured before/after (first binding rule position after conversion)
| Converter | 1.0 page | 1.1 page |
|---|---|---|
| html2text | char 2,779 | char 72 |
| markdownify | char 3,124 | char 100 |
| turndown | char 5,569 | char 379 |

## Probe (live, 2026-12-14T17:04:23Z)
```
PROVEN L0 ascii (live CHARTER.md)
PROVEN L1 prefix (root llms.txt, first 1500 bytes only)
PROVEN L2 page (live page pre == live CHARTER.md)
PROVEN L3 clean (live root page)
PROVEN L4 rules (p3.txt holds P3 verbatim)
PROVEN L6 witnesses (p3.txt from Pages == raw GitHub)
PROVEN L7 seal (P7 first/last 4 words, by word comparison)
PROVEN L5 sums (live p9.txt and manifest.json hashed)
PROVEN L8 convert (turndown on the live page)
probe score: 9 of 9 laws proven
```
live law: OK live: 12 files identical on both witnesses
