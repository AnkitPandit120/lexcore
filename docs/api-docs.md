# API docs (doc-gen4)

The Lean API reference is built with [doc-gen4](https://github.com/leanprover/doc-gen4) from a
nested Lake project, `docbuild/`, so doc-gen4 never enters lexcore's own manifest and projects
that require lexcore never download it.

## Build locally

```sh
lake build                         # the library first
cd docbuild && lake build Lexcore:docs
python3 -m http.server -d .lake/build/doc 8000   # then open http://localhost:8000/Lexcore.html
```

The first build compiles doc-gen4 and documents `Init`, `Lean`, `Lake` and `Std` as well as
`Lexcore`: about 10 minutes and 250 MB of HTML. Later builds only redo changed modules. Serve the
output over HTTP: opened as files, the search and navigation scripts are blocked by the browser.
Source links point at the commit on GitHub (set `DOCGEN_SRC=file` for local file links).

## In CI

`.github/workflows/docs.yml` builds the docs whenever the Lean sources, the toolchain or
`docbuild/` change (and on demand), and uploads the site as the `api-docs` build artifact,
kept for 7 days. Download it from the workflow run's summary page.

## Bumping the toolchain

`docbuild/lakefile.toml` pins doc-gen4's `rev` to the toolchain tag. In the same commit as a
`lean-toolchain` bump, set `rev` to the new tag and run `lake update doc-gen4` in `docbuild/`
(it rewrites `docbuild/lake-manifest.json` and `docbuild/lean-toolchain`). CI fails if the
toolchain, `docbuild/lean-toolchain` and the `rev` disagree.

## Publishing

Not yet. The repository is private, and GitHub Pages is turned on at launch by the owner. The
launch step adds a deploy job to `docs.yml` (`actions/upload-pages-artifact` and
`actions/deploy-pages`, Pages source "GitHub Actions", served under `/api/`), as planned in
[docs/ecosystem/docs-docgen-verso.md](ecosystem/docs-docgen-verso.md).
