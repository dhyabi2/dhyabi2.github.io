# Benchmark: what makes a document readable by AI agents

## Best existing practice (leaders)

| # | Practice | Who does it | Why it is the best known way | Source |
|---|---|---|---|---|
| R1 | `/llms.txt` index at the site root | llmstxt.org proposal; adopted by Anthropic, Stripe, Mintlify docs | One small, predictable URL tells an agent where the content is | https://llmstxt.org |
| R2 | A Markdown twin of every page (append `.md`) | Stripe docs, Mintlify-hosted docs | The agent skips HTML parsing; it gets the author's text | https://docs.stripe.com/llms.txt |
| R3 | `llms-full.txt`: the whole corpus in one file | Mintlify, Anthropic docs | One fetch, no link-following | https://llmstxt.org |
| R4 | Content negotiation: `Accept: text/markdown` returns Markdown | Cloudflare "Markdown for Agents" (2025) | Same URL serves people and agents | https://blog.cloudflare.com/markdown-for-agents/ |
| R5 | Plain-text standards with stable section numbers | IETF RFCs (rfc-editor.org .txt) | Fixed-width ASCII, numbered sections, cited by number for decades | https://www.rfc-editor.org/rfc/rfc7322 |
| R6 | Published checksums beside files | Linux distributions (`SHA256SUMS`) | Anyone can check a copy with one standard command | https://ubuntu.com/tutorials/how-to-verify-ubuntu |
| R7 | Schema.org JSON-LD | Search engines | Machine-readable metadata | https://schema.org/CreativeWork |
| R8 | robots.txt + sitemap.xml | Every crawler | Discovery and permission | https://www.sitemaps.org |
| R9 | Semantic HTML with no JavaScript needed | Accessibility practice (WCAG) | Converters and screen readers both work | https://www.w3.org/WAI/standards-guidelines/wcag/ |
| R10 | Inverted pyramid: the most important text first | Journalism; RFC abstracts | Survives truncation and skimming | https://www.rfc-editor.org/rfc/rfc7322#section-4.3 |

## Why AI agents struggle with our v1.0 site (measured 2026-12-14 on 8549cca)

1. **Fetch tools summarize HTML.** Many agent fetch tools turn HTML into Markdown and then hand it to a small model
   that summarizes. The exact wording of a rule is lost, so it cannot be quoted, and the hash cannot match.
2. **The binding rules start late.** 2,595 visible characters (of 10,962) come before the first binding rule on
   index.html, and 1,998 bytes in CHARTER.md. A tool that keeps only the start of a page can miss the rules.
3. **The page carries noise.** index.html is 18,768 bytes for about 10 KB of text: 1,705 bytes of CSS, 728 bytes of
   JSON-LD, and 434 HTML tags. Agents pay for all of it in tokens and truncation budget.
4. **The "canonical" Markdown contains HTML.** CHARTER.md holds 23 raw `<a id="...">` tags, which show up as noise
   in plain-text readers and break some Markdown converters.
5. **Fragments never reach the server.** `#p3` is resolved in a browser. A GET tool fetches the whole page, so no URL
   returns just one rule.
6. **Most agents cannot compute SHA-256.** An agent with only a GET tool and no code execution cannot check the
   published hash, so verification was impossible for exactly the agents this site is for.
7. **Non-ASCII typography.** CHARTER.md holds 22 non-ASCII characters (em dashes, curly quotes, arrows, a middle
   dot). They are a mojibake risk when a tool assumes the wrong charset, and they make exact-match quoting brittle.
8. **Static hosting cannot negotiate content.** GitHub Pages ignores `Accept: text/markdown`, so R4 is not
   available. Agents must be told the plain-text URLs explicitly, in the first bytes they read.
9. **The root llms.txt holds only links.** An agent that reads one file gets pointers, not the rules (R3 missing).
10. **The manifest points at fragments** (`CHARTER.md#p1`) that do not resolve in plain Markdown files.
11. **Line-wrapped prose across 120 columns** is fine for models but splits sentences across lines, so naive
    grep-style quoting by agents with code can fail to match a whole rule.
12. **Design reads as generic.** A kicker label, a grey "facts" box, an inline table of contents and hover anchors
    are the stock pattern of generated pages, and none of it helps a reader.
