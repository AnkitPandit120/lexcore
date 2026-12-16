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
- **Phase 0:** self-host Loogle over lexcore locally (`lake env loogle --module Lexcore "..."`). Wire it into the agent tooling (see [AI and agents](ai-agents.md)) and test whether searching by type shape suits lexcore (for example `Provision → Observation`, `_ → Tri`).
- **Phase 2:** once public and stable, the owner asks LeanExplore's maintainers whether they will index lexcore. They already index PhysLean, a non-Mathlib domain library. Semantic search over provision docstrings is where lexcore benefits most, because users will search for "financial promotion restriction" and not a type signature.
- Docstrings matter more than anything else here. Every semantic engine indexes docstrings and names. The docstring rule in [docs](docs-docgen-verso.md) also does the discoverability work.

## Lean Zulip (leanprover.zulipchat.com)

Facts:
- `#announce` is where releases and new projects are announced. Discussion then moves to a separate topic, usually in `#general`. Paperproof followed this pattern ([archive example](https://leanprover-community.github.io/archive/stream/113488-general/topic/paperproof.20discussion.html), [release checklist](https://www.leanprover.cn/lean4/dev/release_checklist.html)).
- The biggest streams are `#new members`, `#general`, `#lean4`, `#mathlib4` and `#Is there code for X?` ([archive](https://leanprover-community.github.io/archive/)). Larger projects get their own channels (e.g. Carleson, PFR) ([Carleson paper](https://arxiv.org/pdf/2609.31334)).
- There is a "Project intentions" channel, fed by the `leanprover-community/project-intentions` board, where projects register what they plan to formalise ([PR #38](https://github.com/leanprover-community/project-intentions/pull/38)).
- The community "strongly prefers" real names as display names, wants a new topic per discussion (no hijacking), and expects users to follow the community guidelines ([meet page](https://leanprover-community.github.io/meet.html)).
- No law or regulation channel turned up in public sources. The owner should check the live channel list before posting.

**Etiquette plan (owner, at launch, not before):**
1. **One** announcement in `#announce`, posted by the owner under their real name. Topic "lexcore: G20 financial regulation in Lean 4". Say what it is, what is proved, what is *not* claimed (the formalisation is an interpretation and not legal advice), the licence and how to contribute. Link the docs and the blueprint.
2. Open a discussion topic in `#general` and link it from the announcement.
3. Register the per-jurisdiction formalisation plan in **Project intentions** if the board accepts non-mathematics projects. Check first.
4. Later, technical questions go to `#lean4` (language and Lake issues) or `#Is there code for X?`, never as cross-posts.
5. Only if sustained interest appears, ask the admins for a dedicated channel (for example "law and regulation"), ideally jointly with lean-us-law and lean-cn-law, so the channel serves the field and not one project.
6. No @-mentions of people who haven't engaged. This matches the org's launch tagging rules.

## Community lists and registries

- **awesome-formal-law** (lexifina, CC0) indexes **369** law-formalisation projects, most in Lean 4, as of 2026-12-14. It has **no financial-regulation category** and only scattered entries that touch the area (Korean Capital Markets Act, Chinese securities regulation, El Salvador banking law). It also hosts a draft `STANDARDS.md` for common ways to report findings and confidence ([list](https://github.com/lexifina/awesome-formal-law)). **Phase 1:** the owner submits lexcore through its CONTRIBUTING process. **Phase 2:** take part in the standards draft (see [legal interop](legal-interop.md)).
- **Reservoir**: see [Lake and Reservoir](lake-reservoir.md).
- **Palomar** (FRO + ICARM, Aug 2026) is a registry of Lean-verified *mathematics*, with immutable entries and `formalization.yaml` ([about](https://palomar-registry.org/about.html), [Tao](https://terrytao.wordpress.com/2026/08/18/palomar-a-registry-of-lean-verified-mathematics/)). **Not a fit** for regulation. Its metadata design (pinned commit, pinned toolchain, independent kernel replay with nanoda) is a good model for lexcore's own release attestations, though.
- **Events:** Lean Together 2027 (virtual, 15–19 Feb 2027) and Leaning In! 2027 (Berlin, 25 Feb 2027) ([events](https://leanprover-community.github.io/events.html)). If launch comes before the talk deadline, a short Lean Together talk is the most direct way to reach the community. The owner decides.
