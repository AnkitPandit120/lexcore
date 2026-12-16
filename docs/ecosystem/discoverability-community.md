# Discoverability: search engines, Zulip, community lists

_Checked 2026-12-16._

## Lean search engines

| Engine | Kind | Status (Dec 2026) | What it indexes |
|---|---|---|---|
| **Moogle** (Morph Labs) | semantic | **offline** | n/a |
| **Loogle** (nomeata) | name and type-pattern | active | Mathlib on the hosted site. The binary can **index any Lake project on the same toolchain** with `--module`, with no dependency needed ([repo](https://github.com/nomeata/loogle)) |
| **LeanSearch** (PKU BICMR) | semantic | active, v2 May 2026 | Mathlib |
| **Lean Finder** | semantic + proof-state | active, V2 Oct 2026, top of the Dec 2026 benchmark | Mathlib |
| **LeanExplore** | semantic, Python API, **MCP** | active | Batteries, Init, Lean, Mathlib, PhysLean, Std, so non-Mathlib packages do get added |
| Octo Search, Lean State Search, LeanDex | various | active | mostly Mathlib |

Status and benchmark come from LeanExplore Bench, arXiv 2612.00494 (Dec 2026). Its authors build LeanExplore, so read its rankings with that in mind ([paper](https://arxiv.org/html/2612.00494), [LeanExplore](https://arxiv.org/pdf/2506.11085), [community blog](https://leanprover-community.github.io/blog/posts/searching-for-theorems-in-mathlib/)).

**Actions**
- **Now:** self-host Loogle over lexcore locally (`lake env loogle --module Lexcore "..."`). Wire it into the agent tooling (see [AI and agents](ai-agents.md)) and test whether searching by type shape suits lexcore (for example `Provision → Observation`, `_ → Tri`).
- **Later:** LeanExplore already indexes PhysLean, a non-Mathlib domain library, so lexcore is a candidate once it has stable releases. Semantic search over provision docstrings is where lexcore benefits most, because users will search for "financial promotion restriction" and not a type signature.
- Docstrings matter more than anything else here. Every semantic engine indexes docstrings and names. The docstring rule in [docs](docs-docgen-verso.md) ([#64](https://github.com/esploro-group/lexcore/issues/64)) also does the discoverability work.

## Lean Zulip (leanprover.zulipchat.com)

Facts:
- `#announce` is where releases and new projects are announced. Discussion then moves to a separate topic, usually in `#general`. Paperproof followed this pattern ([archive example](https://leanprover-community.github.io/archive/stream/113488-general/topic/paperproof.20discussion.html), [release checklist](https://www.leanprover.cn/lean4/dev/release_checklist.html)).
- The biggest streams are `#new members`, `#general`, `#lean4`, `#mathlib4` and `#Is there code for X?` ([archive](https://leanprover-community.github.io/archive/)). Larger projects get their own channels (e.g. Carleson, PFR) ([Carleson paper](https://arxiv.org/pdf/2609.31334)).
- There is a "Project intentions" channel, fed by the `leanprover-community/project-intentions` board, where projects register what they plan to formalise ([PR #38](https://github.com/leanprover-community/project-intentions/pull/38)).
- The community "strongly prefers" real names as display names, wants a new topic per discussion (no hijacking), and expects users to follow the community guidelines ([meet page](https://leanprover-community.github.io/meet.html)).
- No law or regulation channel turned up in public sources.

## Community lists and registries

- **awesome-formal-law** (lexifina, CC0) indexes **369** law-formalisation projects, most in Lean 4, as of 2026-12-14. It has **no financial-regulation category** and only scattered entries that touch the area (Korean Capital Markets Act, Chinese securities regulation, El Salvador banking law). It also hosts a draft `STANDARDS.md` for common ways to report findings and confidence ([list](https://github.com/lexifina/awesome-formal-law)). The standards draft is where a shared provision identity and hash convention could live (see [legal interop](legal-interop.md)).
- **Reservoir**: see [Lake and Reservoir](lake-reservoir.md).
- **Palomar** (FRO + ICARM, Aug 2026) is a registry of Lean-verified *mathematics*, with immutable entries and `formalization.yaml` ([about](https://palomar-registry.org/about.html), [Tao](https://terrytao.wordpress.com/2026/08/18/palomar-a-registry-of-lean-verified-mathematics/)). **Not a fit** for regulation. Its metadata design (pinned commit, pinned toolchain, independent kernel replay with nanoda) is a good model for lexcore's own release attestations, though.
