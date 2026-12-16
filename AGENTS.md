# AGENTS.md

Instructions for coding agents (Claude Code, Codex, Cursor, Copilot and others) that use or change
lexcore. People are welcome to read it too.

lexcore is financial regulation pinned to verbatim source text (sha256), formalised in Lean 4,
with a written observation for every interpretive choice. Formalisations are readings of the
text, not legal advice.

## Use the CLI

```sh
uv sync --all-extras
uv run lexcore guide --json        # the stable CLI contract; read it instead of scraping --help
uv run lexcore verify              # exit 0 iff every hash and manifest entry checks
uv run lexcore show "legislation-uk:ukpga/2000/8/section/21(3)" --json
uv run lexcore list --stale --days 30 --json
uv run lexcore observations Lexcore.UK.FSMA.S21
```

Exit codes: 0 success, 1 a check failed, 2 usage error, 3 (`fetch`) a source must be checked by
hand.

## Hard rules

- **Never write legal text or a hash yourself.** Text comes from the corpus. The corpus comes from
  a primary source through `python -m lexcore.ingest`. A hash comes from `lexcore show`.
- **Never edit `corpus/`, `Lexcore/Corpus/` or `index/registry.json` by hand.** Regenerate them
  with `lexcore gen-lean` and `lexcore registry --export`.
- **Never re-pin silently.** If a source changed, the re-pin goes in a pull request that also
  updates every formalisation and observation citing the changed provisions.
- **Respect licences.** A document with `store_text: false` must never have its text committed,
  quoted in an issue, or printed in logs.
- **Proofs are real.** No `sorry`, `admit`, `native_decide` or new axioms.
  `lake env lean scripts/AuditAxioms.lean` must pass.
- **Every interpretive choice gets an `@[observation]`** with a verbatim quote, the chosen
  reading, the rejected alternatives with reasons, and the effect on the model. See
  [FORMALISATION.md](FORMALISATION.md).
- **Fail closed.** An unknown fact must never lead to `compliant`. Prove it.
- No mathlib (disk and build time). Lean core only.

## Checks before you hand back work

```sh
uv run ruff check . && uv run ruff format --check .
uv run pytest
uv run lexcore verify && uv run lexcore gen-lean --check
lake build && lake env lean scripts/AuditAxioms.lean
uv run lexcore registry --export && git diff --exit-code index/registry.json
```

## Layout

```
corpus/                 verbatim provisions + MANIFEST.json
src/lexcore/            corpus.py, hashing.py, verify.py, drift.py, leangen.py, registry.py, cli.py
src/lexcore/ingest/     connectors (sources/), segmenter, marker detector, polite fetcher
Lexcore/                Core, Theorems, Lits, Audit, Provision, Observation; formalisations
Lexcore/Corpus/         generated provision definitions
index/registry.json     generated citations and observations
scripts/                ExportRegistry.lean, AuditAxioms.lean, drift_issues.py
```
