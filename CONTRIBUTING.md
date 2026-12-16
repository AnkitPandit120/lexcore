# Contributing to lexcore

Thank you for helping. We welcome four kinds of contribution, and value the first two most:

- **Corrections** to a formalisation or an observation, citing the provision text.
- **New formalisations** of provisions already in the corpus. Follow
  [FORMALISATION.md](FORMALISATION.md).
- **New corpus documents** from primary sources, especially from G20 economies not yet covered.
- **Tooling**: connectors, checks and documentation.

## Finding and claiming work

- Open work is on the [Esploro roadmap board](https://github.com/orgs/esploro-group/projects/1).
  Issues labelled `good first issue` are small and say what "done" means. `register` issues are
  source research (licences, official URLs) and need no Lean.
- To claim an issue, comment on it. If there has been no activity for two weeks, someone else may
  pick it up.
- Questions are welcome in the [Esploro Discussions](https://github.com/orgs/esploro-group/discussions).

## Setup

You need [uv](https://docs.astral.sh/uv/) and, for the Lean side,
[elan](https://github.com/leanprover/elan). The toolchain is pinned in `lean-toolchain`. There is
no mathlib, so the first `lake build` takes about a minute.

```sh
uv sync --all-extras
uv run lexcore verify
lake build
```

## Checks (all must pass; CI runs them)

```sh
uv run ruff check . && uv run ruff format --check .
uv run pytest
uv run lexcore verify                 # corpus hashes and manifest
uv run lexcore gen-lean --check       # Lexcore/Corpus/ matches the manifest
uv run lexcore check-imports          # every module imported from Lexcore.lean; corpus headers
lake build
lake env lean scripts/AuditAxioms.lean
uv run lexcore registry --export      # then commit index/registry.json if it changed
```

## Adding or updating a corpus document

1. Ingest it from the primary source:
   `uv run python -m lexcore.ingest <source> <doc> [--as-of YYYY-MM-DD]`. This writes
   `corpus/<source>/<doc>.jsonl` and rebuilds `corpus/MANIFEST.json`.
2. Check that the licence allows redistribution. If it does not, the connector must set
   `store_text: false`. The text is then withheld and only the hashes are committed.
3. Run `uv run lexcore gen-lean` and commit the generated Lean with the corpus change.
4. If any provision a formalisation cites has changed, `lake build` fails. Update those
   formalisations and their observations in the same pull request, and say in the description
   what changed in the law.

Never edit a corpus file by hand, and never write a hash yourself.

A new source (a new country's legislation site) needs a connector in `src/lexcore/ingest/sources/`
that respects the site's robots.txt and terms, segments documents into provisions with stable ids,
and records the licence and attribution. Open an issue first to agree the id scheme.

## Pull requests

- Keep them small: one document, or one formalisation, per pull request.
- Explain in the description which observations you added or changed, and why.
- Do not mark anything as legally reviewed unless it has been reviewed, and say by whom.
- Commit messages: an imperative subject, and a short body that says why.

## Licence

By contributing, you agree that your code contributions are licensed under Apache-2.0. Corpus
texts keep their source licences. See [NOTICE](NOTICE).

No CLA or DCO sign-off is needed.

## Conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues as
described in [SECURITY.md](SECURITY.md), not in public issues.
