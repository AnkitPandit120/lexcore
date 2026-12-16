# Ready-to-file issues

**Not filed.** These are drafts. File them once the owner agrees. Phase 0 issues can go on the private repo; Phase 1 and 2 issues are better filed at or after launch. Proposed labels: `ecosystem`, `lean`, `ci`, `docs`, `python`, `interop`, `agents`, `phase-0`, `phase-1`, `phase-2`, `owner`, `good first issue`.

---

### 1. ADR: lexcore has no runtime dependencies (no Mathlib, no Batteries)
**Labels:** `ecosystem`, `lean`, `phase-0`

Record the decision in `docs/adr/`. Rationale and sources are in `docs/ecosystem/dependencies-linters.md`: Mathlib costs consumers about 1 GB to download and about 8 GB on disk, and ties their toolchain to Mathlib's. lexcore's semantics need only core Lean. Peer projects (lean-us-law, lean-cn-law) are core-only.

- [ ] ADR merged
- [ ] CI fails if `lakefile.toml` gains a `[[require]]` (the nested `docbuild/`, `lint/`, `blueprint/` and `site/` packages are exempt)

### 2. Complete Lake metadata and commit the root lake-manifest.json
**Labels:** `ecosystem`, `lean`, `phase-0`

Reservoir needs a root `lake-manifest.json` and reads `description`, `keywords`, `homepage`, `license` and `versionTags` (see `lake-reservoir.md`).

- [ ] `description`, `keywords`, `homepage` (placeholder) and `license` set
- [ ] `lake-manifest.json` committed at the root
- [ ] `lake reservoir-config` output checked into the PR description

### 3. Split libraries: Lexcore (core) and LexcoreCorpus (generated + jurisdictions)
**Labels:** `lean`, `phase-0`

Let rule-pack authors depend on the semantics without building the corpus. Update `defaultTargets` and the import check accordingly.

### 4. Adopt the Lean module system in core and generated corpus
**Labels:** `lean`, `phase-0`

Stable since 4.27. Mark API declarations `public`, keep proofs private, and update the generator to emit `module` headers. Measure the time for a full rebuild and an incremental rebuild before and after.

### 5. Independent kernel replay in CI
**Labels:** `ci`, `phase-0`

Keep the current Lean job (pinned elan with checksum, escape-hatch grep, `scripts/AuditAxioms.lean`, provenance re-pin test). Add leanchecker and nanoda replay. One way is a second job using `leanprover/lean-action@v1` with `build-args: --wfail`, `axiom-audit` (allow `propext,Quot.sound`, root `Lexcore`), `leanchecker: true`, `nanoda: true`, `nanoda-allow-sorry: false`, `use-mathlib-cache: false`. Pin with Dependabot on the `github-actions` ecosystem.

### 6. CLI check: every module imported, headers and hash lines present, tag equals version
**Labels:** `python`, `ci`, `phase-0`, `good first issue`

Replaces Batteries `mk_all --check` without adding the dependency. Three checks:
1. Every `.lean` file under `Lexcore/` is reachable from `Lexcore.lean`.
2. Every corpus file has a module docstring with its citation, source URL, version date and hash.
3. On tag builds, `"v" + version` equals the tag.

### 7. Nested lint/ package with Batteries runLinter
**Labels:** `ci`, `lean`, `phase-0`

A `lint/lakefile.toml` that requires lexcore (path `../`) and Batteries, with `lintDriver = "batteries/runLinter"` and a committed `nolints.json`. Also turn on core `linter.missingDocs` for `Lexcore` in `[leanOptions]`.

### 8. Generator: emit docstrings for every Provision and Observation
**Labels:** `python`, `docs`, `phase-0`

Format: first line is the citation (instrument, section, version date), then the source URL, then `sha256:` hash. doc-gen4 and every semantic search engine index these.

### 9. doc-gen4 in nested docbuild/, built in CI as an artifact
**Labels:** `docs`, `ci`, `phase-0`

Follow doc-gen4's nested-project template, pinning `rev` to the toolchain tag. CI runs `lake build Lexcore:docs` and uploads the result with `actions/upload-artifact`. **Do not deploy while private.**

### 10. Bump to Lean v4.37.0 and automate bumps with lean-update
**Labels:** `ci`, `lean`, `phase-0`

v4.37.0 has been stable since 2026-12-14. Make `ci.yml` derive `LEAN_TOOLCHAIN` from `lean-toolchain`, or the bump bot's PRs will fail the pin check. Add `leanprover-community/lean-update` (daily cron + dispatch, `update_if_modified: lean-toolchain`, `on_update_succeeds: pr`). Open PRs through a GitHub App token so CI runs on them. The same PR bumps doc-gen4, Verso and Batteries revs in the nested packages and updates the compatibility table. Policy: on the new stable within 7 days, and a minor version bump per toolchain change.

### 11. Versioning policy, CHANGELOG and toolchain-compatibility table
**Labels:** `ecosystem`, `phase-0`

Semver `v0.x.y` tags are the only `v*` tags (Reservoir's default `versionTags`). A toolchain or corpus change means a minor bump, and an observation text fix means a patch. Add the README table mapping lexcore version to Lean toolchain.

### 12. Akoma Ntoso identifiers on Provision; ingest UK text from /data.akn
**Labels:** `interop`, `python`, `phase-0`

Store the AKN `eId` and FRBR Work/Expression URI on each `Provision`, and hash the normalised AKN element text. Use legislation.gov.uk `/{type}/{year}/{number}/section/{n}/{date}/data.akn` for FSMA s21. Record the source format per jurisdiction in the register.

### 13. llms.txt and a lean-lsp-mcp section in AGENTS.md
**Labels:** `agents`, `docs`, `phase-0`

`AGENTS.md` already covers the CLI and the hard rules. Add `llms.txt`, and in AGENTS.md document `claude mcp add lean-lsp uvx lean-lsp-mcp` (and equivalents for other agents) against a lexcore checkout.

### 14. `lexcore mcp`: lookup-only MCP server
**Labels:** `agents`, `python`, `phase-0`

Wrap the existing CLI contract (`lexcore guide --json`, `show`, `list`, `observations`) as tools: `search_provisions`, `get_provision` (text, hash, URL, version date, AKN id), `list_observations`, `get_blueprint_status`, `diff_versions`. Read-only. No Lean needed.

### 15. [owner] Confirm licence holder; keep LICENSE Apache-2.0 only
**Labels:** `owner`, `ecosystem`, `phase-0`

Reservoir indexes only repos whose GitHub-detected licence is OSI-approved. The current Apache-2.0 `LICENSE` + `NOTICE` + `corpus/MANIFEST.json` licences are compatible. Confirm the copyright-holder line (org-wide decision). Never append source-text terms to `LICENSE` itself.

### 16. [owner] Launch checklist: Reservoir and docs deploy
**Labels:** `owner`, `ecosystem`, `phase-1`

- [ ] Repo public (joint launch)
- [ ] Turn on `check-reservoir-eligibility` in CI, tag `v0.1.0`
- [ ] Deploy API docs on push to `main`
- [ ] Confirm the listing at `reservoir.lean-lang.org/@esploro-group/lexcore` within 2 to 3 days, and file "Request for indexing" on `leanprover/reservoir` if it is missing

### 17. Verso guide v0
**Labels:** `docs`, `phase-1`

A nested `site/` package using the Verso Manual genre. Chapters: Reading lexcore, UK (FSMA s21), Building on lexcore, Interop. Every Lean snippet must type-check.

### 18. Verso Blueprint pilot: UK
**Labels:** `docs`, `lean`, `phase-1`

A nested `blueprint/` package. Nodes reference declarations with `(lean := "...")`, with no `@[blueprint]` in the library. The generator writes nodes from the register, so unencoded provisions show as "not started". Publish it with the docs.

### 19. [owner] Zulip announcement and community listings
**Labels:** `owner`, `phase-1`

One `#announce` post under a real name, plus a discussion topic in `#general`. No @-mentions. Check that Project intentions accepts non-mathematics projects before registering. Submit to awesome-formal-law via CONTRIBUTING. Draft text goes in `discussion-drafts/` first.

### 20. Verdict evaluation via LeanInteract
**Labels:** `python`, `agents`, `phase-1`

The Python package evaluates `Pack.verdict` through the Lean REPL (LeanInteract) and never through a Python reimplementation. Expose it as the `evaluate_scenario` MCP tool.

### 21. Benchmark v0 (UK) with a private held-out split
**Labels:** `agents`, `phase-1`

Tasks: autoformalisation, scenario verdicts, consistency proofs (`sorry` stubs), and observation retrieval. Formats: REPL JSON (Kimina/LeanInteract) and `sorry` files (Pantograph/LeanDojo-v2). Split by jurisdiction and version date, and keep the held-out set out of the public repo.

### 22. Blueprints for all G20 jurisdictions in the register
**Labels:** `docs`, `lean`, `phase-2`

Depends on #18. Add a summary page with progress across jurisdictions.

### 23. Exports: AKN references, OpenFisca parameters, experimental Catala scopes
**Labels:** `interop`, `python`, `phase-2`

Start with the stable JSON schema, then derive AKN references from it, then OpenFisca YAML with the lexcore citation and hash in `metadata.reference`, then Catala scopes (experimental).

### 23b. Cross-reference eCFR Title 17 with lean-us-law
**Labels:** `interop`, `phase-2`

lexcore pins 17 CFR provisions (e.g. 230.501–506, 240.15c3-5). lexifina/lean-us-law encodes the CFR too. Compare text hashes and identifiers, and record any divergence. This is a concrete first collaboration.

### 24. Differential tests against Catala and OpenFisca encodings
**Labels:** `interop`, `phase-2`

Where a Catala or OpenFisca encoding covers the same provision, run its cases and parameters against lexcore. Each difference becomes an `Observation`.

### 25. [owner] Shared provision identity and hash convention (awesome-formal-law STANDARDS.md)
**Labels:** `owner`, `interop`, `phase-2`

Propose lexcore's normalisation, hash and AKN identifier scheme as a draft standard. Explore a minimal shared `Provision` interface with lean-us-law and lean-cn-law.

### 26. Lean Beam and Nerodia integration
**Labels:** `agents`, `python`, `phase-2`

When Lean Beam ships with stable Lean, document it as the default agent interface. Prototype a Nerodia wheel for verdict evaluation without a Lean install.

### 27. Weekly non-blocking job against the latest Lean release candidate
**Labels:** `ci`, `phase-2`

Catch breakage about 4 weeks early. Report the status without blocking `main`.

### 28. [owner] Ask LeanExplore to index lexcore; offer lexcore as a FRO downstream regression target
**Labels:** `owner`, `ecosystem`, `phase-2`

Only after several stable releases.
