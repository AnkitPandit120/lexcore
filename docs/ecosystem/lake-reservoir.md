# Lake packaging and Reservoir

_Checked 2026-12-16. Sources are linked inline._

## What Reservoir needs

Reservoir is Lake's package index. There is no submission form. It crawls GitHub about once a day and lists a repository that meets all four of these conditions ([inclusion criteria](https://reservoir.lean-lang.org/inclusion-criteria)):

1. A **public** GitHub repository that is not a fork. A repository generated from a template counts as a fork.
2. A file named exactly `lake-manifest.json` at the **repository root**.
3. A licence that GitHub detects and that the SPDX list marks **OSI-approved**. Lake's `license` field takes a single SPDX identifier ([Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/)).
4. **At least 2 GitHub stars.**

Automatic discovery has been missing some eligible packages lately. In December 2026, maintainers who met all four criteria still opened "Request for indexing" issues ([#144](https://github.com/leanprover/reservoir/issues/144), [#148](https://github.com/leanprover/reservoir/issues/148)). The page asks you to report it on the tracker if a package is still missing after a few days.

**What this means for lexcore**
- Keep `reservoir = true`, the default, so the package is indexed.
- The repo is root-level Lake, so `lake-manifest.json` must be committed at the root. With no dependencies it is tiny, but it must exist.
- **Licence: already in the right shape.** The repo has an Apache-2.0 root `LICENSE` and a `NOTICE` saying that `corpus/`, `Lexcore/Corpus/` and `index/` keep each source's licence, recorded per document in `corpus/MANIFEST.json`. Keep it this way. The `LICENSE` file GitHub detects has to be one OSI licence. The verbatim regulatory text in the corpus is under each jurisdiction's own reuse terms, which are often not OSI (UK text, for instance, is Crown copyright under the Open Government Licence). Those terms belong in `NOTICE` and the manifest (as now), never in the root `LICENSE`. If they go in the root file, GitHub detects "Other" and Reservoir skips the package. lean-cn-law takes this approach: an Apache-2.0 root licence plus a NOTICE for the statute text ([repo](https://github.com/lean-cn-law/lean-cn-law)).

## Package metadata (`lakefile.toml`)

Reservoir reads `name`, `version`, `versionTags`, `description`, `keywords`, `homepage` and `license`, and fills any gaps from GitHub ([Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/), [PackageConfig API](https://lean-lang.org/doc/api/Lake/Config/PackageConfig.html)). Run `lake reservoir-config` to see exactly what Lake will publish ([example from regula](https://github.com/rbeauchamp/regula/pull/108)).

The fields lexcore sets:

```toml
name = "lexcore"
version = "0.1.0"
description = "Financial regulation as Lean 4: provisions pinned to their verbatim source text and sha256, with written observations on every interpretive choice"
keywords = ["law", "regulation", "rules-as-code", "finance", "compliance", "formal-verification"]
homepage = "https://github.com/esploro-group/lexcore"
license = "Apache-2.0"
licenseFiles = ["LICENSE", "NOTICE"]
defaultTargets = ["Lexcore"]
```

**Naming.** On Reservoir a package's full name is `<owner>/<name>`, so lexcore becomes `esploro-group/lexcore`. Downstream projects require it by scope and name with no git URL, a feature of Lake since Lean 4.10 ([Lean 4.10 release post](https://blog.lean-lang.org/blog/2024-8-1-lean-4100/)):

```toml
[[require]]
name = "lexcore"
scope = "esploro-group"
version = "0.1.0"     # or rev = "v0.1.0"
```

Keep the package name lower-case (`lexcore`) and the library and namespace `Lexcore`, as Batteries and Mathlib do.

## Versioning and tags

- `version` uses `major.minor.patch[-descr]`, and `0.x` means pre-release ([Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/)).
- `versionTags` tells Reservoir which git tags are releases. **By default that is any tag starting with `v` and a digit** ([PackageConfig API](https://lean-lang.org/doc/api/Lake/Config/PackageConfig.html)). Mathlib and Batteries tag the first commit on each new toolchain with that toolchain's version, such as `v4.37.0` ([community tags and branches](https://leanprover-community.github.io/contribute/tags_and_branches.html)). If lexcore also used `v0.x.y` tags, Reservoir would see two clashing series, and regula hit exactly this ([regula](https://github.com/rbeauchamp/regula/pull/108)).
- **Recommendation:** use semver tags (`v0.1.0`, `v0.2.0`, ...) as lexcore's only `v*` tags, and record the toolchain in the release notes and a compatibility table in the README. If toolchain tags are wanted too, give them a non-matching prefix such as `toolchain/v4.37.0`, or narrow `versionTags`, then confirm with `lake reservoir-config`.
- **Bump policy.** A change to `lean-toolchain` forces every consumer onto the same toolchain, so treat it as breaking: before 1.0, that means a minor bump. Paul Butcher's packages follow this policy and their bot writes the changelog entry ([lean-json PR](https://github.com/paulbutcher/lean-json/pull/12)). Changes to the provision corpus (new or amended provisions, new hashes) are a minor bump. Fixes to an observation's text are a patch.
- CI should check that `"v" + version` in `lakefile.toml` equals the tag ([regula issue #598](https://github.com/rbeauchamp/regula/issues/598) shows the pattern). Tracked in [#55](https://github.com/esploro-group/lexcore/issues/55), with the policy in [#67](https://github.com/esploro-group/lexcore/issues/67) and the compatibility table in [#56](https://github.com/esploro-group/lexcore/issues/56).

## Current state

`lakefile.toml` has the metadata above, a root `lake-manifest.json` is committed and the toolchain is `v4.36.0` (the bump to v4.37.0 is [#12](https://github.com/esploro-group/lexcore/issues/12)). The Lake `version` equals the Python package's `version = "0.1.0"`, and [#55](https://github.com/esploro-group/lexcore/issues/55) adds a check that they match.

## Library layout for downstream users

- Lake builds only what a consumer imports, so splitting into several `lean_lib`s is about default targets and making intent clear. Proposed split:
  - `Lexcore`: core semantics (Core, Audit, Theorems, Lits), Provision and Observation.
  - `LexcoreCorpus`: generated `Lexcore/Corpus/*` (today LegislationUK, Ecfr, Eurlex) plus per-jurisdiction formalisations such as `Lexcore/UK/FSMA/S21`. This is optional: if the Python tooling assumes one library, keep one and document which modules to import.
  
  A rule-pack author who needs only the semantics then never builds the corpus. Tracked in [#59](https://github.com/esploro-group/lexcore/issues/59).
- **Adopt the module system.** It has been stable since Lean 4.27 ([4.27.0 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.27.0/)), and Mathlib and its dependencies use it fully. In Mathlib it halved memory use ([FLoC 2026 project update](https://sebasti.a.nullri.ch/files/floc2026.pdf)). Under it, declarations are private by default and proofs stay private. A large generated corpus gains the most from the smaller rebuild surface. Tracked in [#60](https://github.com/esploro-group/lexcore/issues/60).
