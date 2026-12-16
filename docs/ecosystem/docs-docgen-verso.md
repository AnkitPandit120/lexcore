# API docs (doc-gen4) and narrative docs (Verso)

_Checked 2026-12-16._

## doc-gen4: the API reference

doc-gen4 is the standard Lean 4 API doc generator; Mathlib, Batteries and the Lean core docs all use it. Its README recommends a **nested `docbuild/` Lake project**, so that doc-gen4 never enters lexcore's own manifest and downstream users never download it ([Reservoir page / README](https://reservoir.lean-lang.org/@leanprover/doc-gen4)):

```toml
# docbuild/lakefile.toml
name = "docbuild"
reservoir = false
version = "0.1.0"
packagesDir = "../.lake/packages"

[[require]]
name = "lexcore"
path = "../"

[[require]]
scope = "leanprover"
name = "doc-gen4"
rev = "v4.36.0"   # match lean-toolchain; bump together
```

Then run `cd docbuild && lake update doc-gen4 && lake build Lexcore:docs`. Output lands in `docbuild/.lake/build/doc/`.

Things to know:
- **Pin `rev` to the toolchain tag**, not `main`, and bump it in the same PR as `lean-toolchain`. Projects that do this (geolean, math_physics_theory) run `lake -d docbuild update` as part of the bump ([geolean](https://github.com/gmboquet/geolean), [math_physics_theory PR #4](https://github.com/math-physics-lab/math_physics_theory/pull/4)).
- doc-gen4 also documents `Init`, `Lean`, `Lake` and `Std`, which inflates the site. One Mathlib-based project reports 341 MB, under GitHub Pages' 1 GB cap ([sql_equiv PR #498](https://github.com/evelynmitchell/sql_equiv/pull/498)). lexcore has no Mathlib, so it should be far smaller.
- Use `DOCGEN_SRC` to control source links: `file` for a private checkout with no public origin, and the default GitHub links once public.
- If pages come out empty, a stale doc-gen4 binary is the known cause. The fix is `lake clean` in `docbuild/` ([fork README](https://github.com/gametheoryinlean/docgen)).

**What makes doc-gen4 output useful for lexcore.** Every `Provision`, `Observation` and corpus declaration should carry a docstring. Lead with the citation (instrument, section, version date), then the source URL and the text hash. doc-gen4 renders docstrings as Markdown, so the API site doubles as a browsable, hyperlinked register. Enforce this with a docstring check in CI (see [dependencies and linters](dependencies-linters.md)). Generated corpus files should emit their docstrings from the register.

**Phasing**
- Phase 0 (private): build docs in CI on every PR and upload them as a workflow artifact. Do not deploy, because GitHub Pages on a private repo would need a paid plan and Pages sites are public.
- Phase 1 (launch): deploy on push to `main` to the org's docs host (the org pattern is `docs.esploro.group/<repo>/`) or to GitHub Pages. Deploy with `upload-pages-artifact` + `deploy-pages`, and set Pages' source to "GitHub Actions" ([math_physics_theory PR #4](https://github.com/math-physics-lab/math_physics_theory/pull/4)).

## Verso: narrative docs and website

Verso is the Lean FRO's authoring tool, and the Lean reference manual, lean-lang.org, *Theorem Proving in Lean 4* and *Functional Programming in Lean* are written in it. Every Lean code example in a Verso document is type-checked when the document builds ([verso.lean-lang.org](https://verso.lean-lang.org/), [repo](https://github.com/leanprover/verso)). It has:
- a **Manual genre** (`Verso.Genre.Manual`) for long-form documentation, used by the reference manual ([docs](https://verso.lean-lang.org/doc/latest/)).
- a **Blog/website genre** (`Verso.Genre.Blog`), a static site generator for project home pages and blog posts with live Lean code. verso.lean-lang.org is built with it ([Websites docs](https://verso.lean-lang.org/doc/latest/Websites/), [verso-website](https://github.com/leanprover/verso-website)).

Verso, Verso Blueprint and Workbench are explicit priorities in the FRO's Sept 2026 to Feb 2027 roadmap ([Y4-1 roadmap](https://lean-lang.org/fro/roadmap/y4-1/)), so this is the path that is being invested in.

**Why it fits lexcore.** lexcore's promise is that observations are "clear and sourced". A Verso guide can quote a provision's verbatim text beside the Lean that encodes it, and the guide stops building if the Lean no longer type-checks. Documentation then cannot drift from the code, a guarantee no Markdown site offers.

**Proposed structure** (a nested `site/` Lake project, like `docbuild/`, so Verso stays out of lexcore's manifest):
- *Reading lexcore*: Provision, Observation, three-valued verdicts, what "pinned to hash" means.
- One chapter per jurisdiction (UK first, starting with FSMA s21), each linking to that jurisdiction's blueprint (see [blueprint](blueprint.md)).
- *Building on lexcore*: how a downstream package such as carveout requires and extends it.
- *Interop*: export and import with Catala, OpenFisca and Akoma Ntoso (see [legal interop](legal-interop.md)).

**Toolchain caveat.** Verso and Verso Blueprint follow Lean release candidates closely. Confirm a Verso tag exists for lexcore's toolchain before each bump, as with doc-gen4.

**Phasing.** Phase 1: a minimal Manual-genre guide with the four chapters above, served under the same docs host as the API docs, in sub-paths `/api/` and `/guide/`. Phase 2: a project homepage in the website genre, if the org site does not already cover it.
