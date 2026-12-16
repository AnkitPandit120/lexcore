# Lean FRO and community programmes

_Checked 2026-12-16._

The Lean FRO now publishes six-month roadmaps. **Year 4 Part 1** runs from September 2026 to February 2027 ([index](https://lean-lang.org/fro/roadmap/), [Y4-1](https://lean-lang.org/fro/roadmap/y4-1/)). The items that affect lexcore:

| FRO item | Effect on lexcore | When to act |
|---|---|---|
| **Lean Beam** to become a product shipped with Lean | Default agent interface. Adopt it rather than build our own | When it is distributed with a stable Lean |
| **Nerodia** to become the supported Lean→Python path | Lets the Python package call compiled Lean verdicts without a Lean install | Phase 2 prototype. It is WIP now |
| **`lake check` / `--paranoid`** independent kernel checking, comparator in the distribution | Fits lexcore's "kernel-checked" claim. Add to CI | When it ships |
| **Verso, Verso Blueprint, Workbench** hardening | Our docs and blueprint stack | Phase 1 |
| **Code formatter** shipping | Adopt in CI once stable | When it ships |
| **Expanded downstream regression testing** | Offer lexcore as a core-only, non-mathematical canary | Phase 2, owner via Zulip |
| **Module system** stable since 4.27 | Smaller rebuilds and memory for the generated corpus | Phase 0 |
| **Palomar** (with ICARM) | Mathematics only, not a fit. Copy its pinned-toolchain attestation model | n/a |

Community events (from the [events page](https://leanprover-community.github.io/events.html)): **Lean Together 2027**, virtual, 15–19 Feb 2027, and **Leaning In! 2027**, Berlin, 25 Feb 2027. Both are possible venues for a talk after launch. The owner decides and submits.

No FRO grant or fellowship programme for third-party libraries turned up in public sources. Do not plan around one.
