# Lean FRO and community programmes

_Checked 2026-12-16._

The Lean FRO now publishes six-month roadmaps. **Year 4 Part 1** runs from September 2026 to February 2027 ([index](https://lean-lang.org/fro/roadmap/), [Y4-1](https://lean-lang.org/fro/roadmap/y4-1/)). The items that affect lexcore:

| FRO item | Effect on lexcore | When to act |
|---|---|---|
| **Lean Beam** to become a product shipped with Lean | Default agent interface. Adopt it rather than build our own | Later, when it is distributed with a stable Lean ([#80](https://github.com/esploro-group/lexcore/issues/80)) |
| **Nerodia** to become the supported Lean→Python path | Lets the Python package call compiled Lean verdicts without a Lean install | Later: a prototype ([#80](https://github.com/esploro-group/lexcore/issues/80)). It is WIP now |
| **`lake check` / `--paranoid`** independent kernel checking, comparator in the distribution | Fits lexcore's "kernel-checked" claim. Add to CI | Later, when it ships |
| **Verso, Verso Blueprint, Workbench** hardening | Our docs and blueprint stack | Next ([#72](https://github.com/esploro-group/lexcore/issues/72), [#73](https://github.com/esploro-group/lexcore/issues/73)) |
| **Code formatter** shipping | Adopt in CI once stable | Later, when it ships |
| **Expanded downstream regression testing** | lexcore is a cheap, core-only, non-mathematical regression target | Later, once releases are stable |
| **Module system** stable since 4.27 | Smaller rebuilds and memory for the generated corpus | Now ([#60](https://github.com/esploro-group/lexcore/issues/60)) |
| **Palomar** (with ICARM) | Mathematics only, not a fit. Copy its pinned-toolchain attestation model | n/a |
