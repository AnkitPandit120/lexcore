# lexcore in the Lean ecosystem: plan

_Written 2026-12-16. Each area doc cites its sources, and every status was checked on the web on this date. Re-check before acting on anything that is more than a month old, because Lean ships monthly._

lexcore should become the library people `require` when they need financial regulation in Lean. To get there it has to be cheap to depend on, easy to find, documented to Lean-community standards, current with Lean releases, and connected to the wider rules-as-code and AI-for-Lean worlds.

**lexcore stays private until the joint launch with carveout and regulog.** Nothing in this plan registers, publishes, posts or files anything before then. Steps that need the owner are marked **[owner]**.

## Area docs

| Doc | Covers |
|---|---|
| [lake-reservoir.md](lake-reservoir.md) | Lake metadata, Reservoir criteria, naming, versioning, licence |
| [dependencies-linters.md](dependencies-linters.md) | Mathlib vs Batteries vs core-only, linters, trust checks |
| [docs-docgen-verso.md](docs-docgen-verso.md) | doc-gen4 API docs, Verso guide and site |
| [blueprint.md](blueprint.md) | Per-jurisdiction dependency-graph plan (Verso Blueprint) |
| [ci-toolchain.md](ci-toolchain.md) | lean-action, toolchain bump cadence, bump bot |
| [discoverability-community.md](discoverability-community.md) | Loogle, LeanSearch, Lean Finder, LeanExplore, Zulip etiquette, community lists |
| [legal-interop.md](legal-interop.md) | Catala, OpenFisca, Blawx, Akoma Ntoso, LegalRuleML, Lean law projects |
| [ai-agents.md](ai-agents.md) | Lean Beam, lean-lsp-mcp, REPL/Kimina/LeanInteract, Pantograph, LeanDojo-v2, benchmark design |
| [fro-programmes.md](fro-programmes.md) | Lean FRO roadmap items and events that affect lexcore |
| [issues.md](issues.md) | Ready-to-file issues (not filed) |

## Top decisions

1. **No Mathlib. Keep lexcore core-only, with no runtime dependencies at all.** Mathlib costs every consumer about 1 GB to download and about 8 GB on disk, and ties their toolchain to Mathlib's monthly cadence. lexcore's semantics (three-valued conditions, integer and enum comparisons, rule verdicts) need nothing beyond core Lean. The two largest Lean law projects (lean-us-law, lean-cn-law) are core-only too. Batteries is used only from a **nested tooling package**, for `runLinter`. Anything that needs real analysis goes in a separate package. Details in [dependencies-linters.md](dependencies-linters.md).
2. **Reservoir: be eligible on day one, with no manual step.** The root `lake-manifest.json` and the Apache-2.0 `LICENSE` + per-source `NOTICE` are already in place. Still to do: full `lakefile.toml` metadata, semver `v0.x.y` tags as the only `v*` tags, and a minor bump on every toolchain change. Reservoir indexes public repos with at least 2 stars daily. If lexcore is missing after a few days, the owner files a "Request for indexing" issue. Details in [lake-reservoir.md](lake-reservoir.md).
3. **doc-gen4 in a nested `docbuild/`, pinned to the toolchain**, with docstrings required on every provision and observation. Build it as a CI artifact while private, and deploy at launch. **Verso** carries the type-checked narrative guide, and **Verso Blueprint** carries the per-jurisdiction formalisation plan. Both are nested packages, so they never reach downstream manifests.
4. **Stable Lean only, bumped within 7 days, by `lean-update`.** Lean 4.37.0 has been out since 14 Dec 2026, so the first bump is due now.
5. **Agents: lookup through our own MCP server, proofs through lean-lsp-mcp now and Lean Beam later.** Do not build our own Lean interaction layer.

## Phase 0: while private (now until launch)

| # | Action | Owner type | Effort | Depends on |
|---|---|---|---|---|
| 0.1 | Record the core-only dependency policy (ADR in `docs/`). Reject PRs that add a runtime `require` | maintainer | S | none |
| 0.2 | Complete `lakefile.toml` metadata (description, keywords, homepage placeholder, `license`). Commit root `lake-manifest.json`. Split `Lexcore` and `LexcoreCorpus` libs | Lean dev | S | core extraction landing |
| 0.3 | Adopt the module system (`module`, `public` exports) in core and generated corpus files | Lean dev + generator owner | M | 0.2 |
| 0.4 | Keep the existing CI (elan pin, `sorry`/`native_decide` grep, `scripts/AuditAxioms.lean`, provenance re-pin test). Add independent kernel replay (lean-action `leanchecker` + `nanoda`, or call them directly) and `--wfail` | Lean dev | S | none |
| 0.5 | Python CLI checks: every module imported from the root, header/citation/hash lines present, `"v"+version` equals the tag | Python dev | S | none |
| 0.6 | Nested `lint/` package with Batteries `runLinter` and `nolints.json`. Turn on core `linter.missingDocs` for `Lexcore` | Lean dev | S | 0.2 |
| 0.7 | Generator emits docstrings (citation, URL, version date, hash) for every corpus declaration | generator owner | M | G20 register schema |
| 0.8 | Nested `docbuild/` (doc-gen4 pinned to toolchain). CI builds docs and uploads them as an artifact, with no deploy | Lean dev | S | 0.2 |
| 0.9 | Bump to Lean v4.37.0. Make `ci.yml` read the toolchain from `lean-toolchain` rather than the hard-coded `LEAN_TOOLCHAIN` env. Add the `lean-update` workflow (daily, `update_if_modified: lean-toolchain`, PR via App token) | maintainer | S | 0.4 |
| 0.10 | Versioning: `version = "0.1.0"`, semver tags only, CHANGELOG and toolchain-compatibility table | maintainer | S | none |
| 0.11 | AKN identifiers: store AKN `eId`/FRBR URI on `Provision`. Ingest UK text from legislation.gov.uk `/data.akn` | generator owner | M | register |
| 0.12 | Extend the existing `AGENTS.md` with a lean-lsp-mcp section. Add `llms.txt`. `lexcore mcp` wrapping the existing `show` / `list` / `observations` / `guide --json` commands as lookup-only tools | Python dev | M | none |
| 0.13 | Self-hosted Loogle over `Lexcore`, tried by maintainers and agents | Lean dev | S | 0.2 |
| 0.14 | **[owner]** Confirm the licence holder line. The Apache-2.0 `LICENSE` and per-source `NOTICE`/manifest are already Reservoir-compatible | owner | S | org licence decision |

## Phase 1: at launch

| # | Action | Owner type | Effort | Depends on |
|---|---|---|---|---|
| 1.1 | **[owner]** Flip the repo to public, together with carveout and regulog | owner | S | Phase 0, joint launch |
| 1.2 | Turn on lean-action `check-reservoir-eligibility`. Tag `v0.1.0` | maintainer | S | 1.1 |
| 1.3 | **[owner]** Confirm the Reservoir listing within 2 to 3 days. If missing, file "Request for indexing" on `leanprover/reservoir` | owner | S | 1.2, 2 stars |
| 1.4 | Deploy doc-gen4 API docs on push to `main` (org docs host or Pages) | maintainer | S | 0.8, 1.1 |
| 1.5 | Verso guide v0: Reading lexcore, UK chapter, Building on lexcore, Interop | Lean dev + writer | M | 0.8 |
| 1.6 | Verso Blueprint pilot for the UK (FSMA s21 and its cross-references), nodes referenced by name, with no attribute in the library | Lean dev | M | 0.7, 1.5 |
| 1.7 | **[owner]** Zulip: one `#announce` post under a real name, a discussion topic in `#general`, no @-mentions. Check whether Project intentions accepts non-mathematics projects | owner | S | 1.4 |
| 1.8 | **[owner]** Submit to awesome-formal-law through its CONTRIBUTING | owner | S | 1.1 |
| 1.9 | Verdict evaluation in the Python package via LeanInteract (compiled Lean is the source of truth) | Python dev | M | 0.12 |
| 1.10 | Benchmark v0 (UK): autoformalisation, scenario verdicts, consistency proofs, with a private held-out split | ML/Lean dev | M | 1.9 |
| 1.11 | **[owner]** Optional talk proposal for Lean Together 2027 (15–19 Feb) or Leaning In! 2027 | owner | S | 1.1 |

## Phase 2: 3 to 6 months after launch

| # | Action | Owner type | Effort | Depends on |
|---|---|---|---|---|
| 2.1 | Blueprints for every G20 jurisdiction in the register, plus a summary page across jurisdictions | Lean dev | L | 1.6 |
| 2.2 | Export: AKN references and OpenFisca parameter YAML, then experimental Catala scopes. Stable JSON schema for the register | Python dev | M–L | 0.11 |
| 2.3 | Import cross-checks: Catala test scopes and OpenFisca parameters as differential tests | Python dev | M | 2.2 |
| 2.3b | Cross-reference lexcore's eCFR Title 17 provisions with lean-us-law's CFR encoding (same source text, compare hashes and identifiers) | Lean dev | M | 0.11 |
| 2.4 | **[owner]** Contribute a provision identity and hash convention to awesome-formal-law `STANDARDS.md`. Explore a shared minimal `Provision` interface with lean-us-law and lean-cn-law | owner + maintainer | M | 1.8 |
| 2.5 | **[owner]** Ask LeanExplore to index lexcore. Offer lexcore to the FRO downstream regression testing | owner | S | stable releases |
| 2.6 | Lean Beam integration once it ships with Lean. Nerodia binding prototype for the Python package | Lean + Python dev | M | FRO releases |
| 2.7 | Benchmark across jurisdictions and a LeanDojo-v2/Pantograph tracing dataset | ML dev | L | 1.10 |
| 2.8 | Adopt `lake check --paranoid` and the Lean formatter when they ship | maintainer | S | FRO releases |
| 2.9 | Weekly non-blocking CI job against the latest Lean `-rc` | maintainer | S | 0.9 |
| 2.10 | If needed, a separate `lexcore-analysis` package (Mathlib-based) for quantitative proofs | Lean dev | L | demand |

Effort: S is under a day, M is a few days, L is a week or more.

## Explicitly out of scope until launch

No GitHub issues filed. No Reservoir requests. No Zulip, forum or social posts. No submissions to lists, registries or search engines. No Pages deploy. [issues.md](issues.md) is a draft for the maintainers to file once the owner agrees.
