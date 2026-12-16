# Blueprints: a dependency-graph formalisation plan per jurisdiction

_Checked 2026-12-16._

## The options

| Tool | What it is | Status (Dec 2026) |
|---|---|---|
| **leanblueprint** (Massot) | A plasTeX plugin. You write LaTeX with `\uses{}` and `\leanok`, and it renders HTML plus a dependency graph. `checkdecls` confirms that referenced Lean names exist. | Still widely used, e.g. in a cglean CI PR from Aug 2026 ([repo](https://github.com/PatrickMassot/leanblueprint), [cglean PR #6](https://github.com/mdgeorge4153/cglean/pull/6)) |
| **LeanArchitect** (Zhu et al., ITP 2026) | `@[blueprint "label"]` attributes on Lean declarations. Dependencies and proof status are inferred from the code and exported as LaTeX for leanblueprint. It works alongside leanblueprint rather than replacing it. | Active, tagged `v4.37.0-rc1` ([paper](https://arxiv.org/pdf/2601.22554), [ITP version](https://drops.dagstuhl.de/storage/00lipics/lipics-vol382-itp2026/LIPIcs.ITP.2026.25/LIPIcs.ITP.2026.25.pdf), [release](https://github.com/hanwenzhu/LeanArchitect/releases/tag/v4.37.0-rc1)) |
| **Verso Blueprint** (Lean FRO) | Blueprints written as Verso documents that mix TeX and type-checked Lean. Declarations are tagged with `@[blueprint]` and dependencies inferred automatically. Provides `blueprint_graph`, `blueprint_summary` and a progress tracker. `lake exe vbp query` exports labels and dependencies as data. Ships an agent skill under `skills/verso-blueprint/`. | The FRO's "next generation" of blueprints. FLT, Carleson, Sphere Packing and others have been ported. On the Y4-1 roadmap ([repo](https://github.com/leanprover/verso-blueprint), [de Moura, Paris 2026](http://leodemoura.github.io/static/paris2026/), [roadmap](https://lean-lang.org/fro/roadmap/y4-1/)) |

## Recommendation: Verso Blueprint, one per jurisdiction

- It is Lean-native, so there is no LaTeX/plasTeX toolchain in CI. It shares infrastructure with the Verso guide ([docs](docs-docgen-verso.md)), and the FRO is investing in it.
- lexcore is mostly definitions, plus consistency theorems over them. Dependencies between referenced declarations can be computed from the code, so nobody has to maintain `\uses{}` by hand.
- `vbp query` gives a machine-readable graph that the Python package and the register can consume, for example to report "provisions in register but not yet encoded".

## Keep the attribute out of the library

The `@[blueprint]` attribute comes from the Verso Blueprint package, so tagging lexcore's own declarations would make every downstream user depend on Verso. Instead, keep the library free of dependencies and **refer to declarations by name from the blueprint document**, which Verso Blueprint supports: `:::theorem "label" (lean := "Lexcore.UK.FSMA.S21.restriction")` ([README](https://github.com/leanprover/verso-blueprint)). The blueprint lives in a nested `blueprint/` Lake project that requires lexcore by path, the same pattern as `docbuild/`. A generator script in the Python package can write these node references from the register, so nobody maintains them by hand.

## What a lexcore blueprint node is

Mathematical blueprints have definitions, lemmas and theorems. For a jurisdiction:

| Node kind | Example | "Done" means |
|---|---|---|
| Instrument | UK FSMA 2000 | Register entry exists with source URL and version date |
| Provision | FSMA s21 (financial promotion restriction) | `Provision` declared, verbatim text pinned and hash matches |
| Observation | interpretive choice on "in the course of business" | `Observation` declared with source citation |
| Rule / condition | the s21 restriction as a `Rule` | encoded and type-checks |
| Property | exemptions under the FPO are mutually consistent | theorem proved, no `sorry` |

Edges are cross-references: provision A cites provision B, a rule uses an observation, a theorem depends on rules. Cross-reference edges should come from the register's structured data, so the graph shows the legal citation structure as well as the Lean import structure.

Nodes in the register but not yet in Lean render as "not started". The blueprint then becomes the public **formalisation plan** for each jurisdiction, and newcomers can pick a node to work on.

## Plan

- **Next (pilot, [#73](https://github.com/esploro-group/lexcore/issues/73)):** UK only, seeded from FSMA s21 and its immediate cross-references. A nested `blueprint/` Lake project, built in CI and published beside the docs.
- **Later ([#76](https://github.com/esploro-group/lexcore/issues/76)):** one blueprint per G20 jurisdiction in the register, generated scaffolding from register entries, a summary page across jurisdictions.
- **Fallback:** if Verso Blueprint lags lexcore's toolchain (it tracks release candidates, [PR #466](https://github.com/leanprover/verso-blueprint/pull/466)), use LeanArchitect + leanblueprint, and generate its LaTeX from the same register data. LeanArchitect's attribute would also have to stay out of the main library.
