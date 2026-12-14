# dhyabi2.github.io

Stable schema host for `io.github.dhyabi2.*` UCP entities (UCP authority binding).

- [`io.github.dhyabi2.nano`](ucp/nano-handler/README.md): Nano (XNO) payment handler. Source and tests: https://github.com/dhyabi2/the-unowned-rail/tree/main/ucp/nano-handler

Also deployed to Vercel (same files, plus content negotiation: `Accept: text/markdown` on /charter/ returns CHARTER.md): https://open-agent-charter.vercel.app/charter/ . Deploy: copy the repo without .git/.ledger, `vercel deploy --prod` in project open-agent-charter (config: vercel.json).
