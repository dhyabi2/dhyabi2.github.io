# Ranking (MANUAL: the Methodology-Tree engine answered 502 and the model account had no balance;
# 1 of 35 brainstorm calls returned an idea, "Sealcard", kept below as I3)

| # | Idea | Mechanism | Feasible on static Pages | Cost | Verdict |
|---|---|---|---|---|---|
| I1 | Prefix-complete text | All binding rules sit in the first 1,200 bytes of every format, so any truncation keeps them | yes | none | **IN** (fixes reasons 2, 8) |
| I2 | The page is the file | index.html is one `<pre>` holding CHARTER.md byte for byte; any HTML-to-text converter yields the canonical text | yes | none | **IN** (fixes 1, 3, 12) |
| I3 | One rule per URL + seals (engine-free model idea "Sealcard") | `/charter/p3.txt` holds one rule; its seal is its first 4 and last 4 words | yes | none | **IN** (fixes 5, 10) |
| I4 | Two witnesses | Every file is served by two independent origins (GitHub Pages and raw.githubusercontent.com); an agent with only GET checks a copy by comparing two fetches, no hashing | yes | none | **IN** (fixes 6) |
| I5 | ASCII only, one rule per line | No mojibake; a rule can be quoted and matched as one line | yes | none | **IN** (fixes 7, 11) |
| I6 | Full rules inline in llms.txt | One fetch gives the rules, not just links | yes | none | **IN** (fixes 9) |
| I7 | SHA256SUMS in `sha256sum -c` format | Agents that can run code check every file with one standard command | yes | none | **IN** (keeps R6) |
| I8 | Content negotiation | Same URL serves Markdown | **no** (static host) | - | OUT: impossible on Pages |
| I9 | JSON-LD, Open Graph, nav, TOC, hover anchors | Metadata and chrome | yes | tokens | OUT: noise for agents, generic look |
| I10 | Proof-of-reading quiz | Agent answers questions to prove it read | needs a server | - | OUT: gimmick, nothing checks it |
| I11 | Hash chain of versions | Order proof | yes | - | OUT: proves order, not meaning |
| I12 | Third witness on getunstuck.space | One more origin | yes | deploy coupling | LATER: adds a dependency |

## The invention

**Verify by comparison, not computation.** A charter that an agent with only an HTTP GET tool can read completely,
quote exactly and authenticate without running code: prefix-complete ASCII text (I1, I5), the page is the file
(I2), one rule per URL with a seal (I3), and two witness origins (I4). Agents that can run code also get
SHA256SUMS (I7).

Prior art: per-section URLs (RFC sections), checksum files (SHA256SUMS), visual fingerprints (SSH randomart, PGP
word lists) and llms.txt all exist. Putting them together so that verification needs no computation, for a document
written for AI agents, is a new combination, not a new primitive.

## Design

Plain text, like an RFC: one column, 72 characters, a monospace face, no chrome. Nothing is decoration;
everything on the page is the charter. Light and dark follow the reader's system.
