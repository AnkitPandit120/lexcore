# Security policy

## Reporting a vulnerability

Please report vulnerabilities through GitHub private vulnerability reporting:
[open a report](https://github.com/esploro-group/lexcore/security/advisories/new) (Security tab,
"Report a vulnerability"). Don't open a public issue, discussion or pull request.

Include what you found, how to reproduce it, and the commit you tested. We aim to acknowledge a
report within a few working days and will keep you updated until it is fixed. We credit reporters
in the advisory unless you'd rather we didn't.

## Scope

lexcore's value is that a pinned text, a hash and a proof mean what they say. Security issues
include, for example:

- a way to change a provision's text in `corpus/` (or the generated `Lexcore/Corpus/`) without
  `lexcore verify`, `lexcore gen-lean --check` or `lake build` failing;
- a formalisation that builds while citing a provision whose pinned hash no longer matches;
- a proof that depends on an axiom other than `propext`, `Classical.choice` and `Quot.sound`
  without `scripts/AuditAxioms.lean` catching it;
- an observation quote that `lexcore registry --check` accepts although it is not verbatim;
- the ingest connectors or `lexcore fetch` reading or writing outside the intended paths, following
  redirects to unintended hosts, or running code from fetched content;
- the drift workflow (`.github/workflows/drift.yml`) being made to run untrusted input with its
  `issues: write` token;
- text from a source whose licence does not allow redistribution (`store_text: false`) being
  committed, printed or published.

A formalisation that reads the law wrongly is a correctness issue, not a security issue. Report
it as a normal issue, quoting the provision text.

## Supported versions

lexcore is pre-1.0. Only the latest commit on `main` is supported.
