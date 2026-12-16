## What this changes

<!-- One document, or one formalisation, per pull request. Link the issue it addresses ("Fixes #N"). -->

## Law it depends on

<!-- For corpus, formalisation or observation changes: the provision ids, what changed in the law (for a re-pin), and which observations you added or changed and why. -->

## Checklist

- [ ] `uv run ruff check .` and `uv run ruff format --check .` pass
- [ ] `uv run pytest` passes
- [ ] `uv run lexcore verify` and `uv run lexcore gen-lean --check` pass
- [ ] `lake build` and `lake env lean scripts/AuditAxioms.lean` pass
- [ ] `index/registry.json` regenerated (`uv run lexcore registry --export`) if Lean changed
- [ ] No corpus file, hash or generated file edited by hand
- [ ] Nothing is marked as legally reviewed unless it was, and the description says by whom
- [ ] If a coding agent helped, I've read and understood the whole change
