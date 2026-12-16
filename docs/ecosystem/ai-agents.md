# AI theorem proving and agents over lexcore

_Checked 2026-12-16._

## The tooling landscape

| Tool | What it does | Notes for lexcore |
|---|---|---|
| **Lean Beam** (Lean FRO) | LSP extensions plus a local broker, exposed as the `lean-beam` CLI and an **MCP server**. Core feature: speculative elaboration at any position (`lean_run_at`) | On the FRO roadmap to become a product that **ships with Lean** ([Reservoir](https://reservoir.lean-lang.org/@leanprover/beam), [Y4-1 roadmap](https://lean-lang.org/fro/roadmap/y4-1/)). The long-term default for agent interaction |
| **lean-lsp-mcp** | MIT-licensed MCP server over the Lean LSP: diagnostics, goals, hover, `lean_run_code`, `lean_multi_attempt`, `lean_verify`, `lean_build`. Search via LeanSearch, Loogle and Lean Finder | Widely used now. `claude mcp add lean-lsp uvx lean-lsp-mcp` ([repo](https://github.com/oOo0oOo/lean-lsp-mcp), [LeaningIn 2026 slides](https://leaning.in/2026/slides/dressler.pdf)) |
| **leanprover-community/repl** | JSON REPL: commands and environments, tactic mode | The base under Kimina and LeanInteract ([Kimina paper](https://arxiv.org/html/2504.21230)) |
| **Kimina Lean Server** | FastAPI server of pooled REPLs with import caching. Built for RL-scale verification | Default toolchain is v4.26.0, so it needs an override for lexcore's toolchain ([repo](https://github.com/project-numina/kimina-lean-server)) |
| **LeanInteract** | Python wrapper for the REPL (0.11.6, Oct 2026) | The simplest route for lexcore's Python package to run Lean ([PyPI](https://pypi.org/project/lean-interact/)) |
| **Pantograph** | Machine-to-machine interface for proof search, data extraction and resuming `sorry` | Mirrored under `leanprover` ([repo](https://github.com/leanprover/Pantograph), [paper](https://theory.stanford.edu/~barrett/pubs/ASM+25.pdf)) |
| **LeanDojo-v2** | Tracing, data extraction and proof search, now built on Pantograph. Calls LLMs over APIs, so the CTranslate2 build that Lean Copilot needed is gone | [arXiv 2611.09048](https://arxiv.org/html/2611.09048), [LeanDojo docs](https://leandojo.readthedocs.io/en/latest/) |
| **Nerodia** (Lean FRO) | Lean→Python FFI in the style of PyO3. Wheels ship without needing Lean. Early WIP; the FRO plans to make it "the supported path for calling Lean from Python" | [repo](https://github.com/leanprover/nerodia), [docs](https://nerodia.lean-lang.org/doc/latest/) |

## How agents should query lexcore

lexcore has two kinds of query, and they need different plumbing:

1. **Lookup** ("what does FSMA s21 say, which observations apply, what is its hash?"). No Lean needed: the register and the generated JSON answer it. Serve it from a **lexcore MCP server in the Python package** (`lexcore mcp`), the same pattern the org's other repos use (sigc, closegate, autoxgb each ship one). The CLI already has a stable JSON contract (`lexcore guide --json`, `show`, `list`, `observations`), so the MCP server is a thin wrapper. Proposed tools: `search_provisions`, `get_provision` (text, hash, source URL, version date), `list_observations`, `get_blueprint_status`, `diff_versions`.
2. **Evaluation and proof** ("does this scenario trigger the restriction?", "prove these two exemptions never both fire"). This needs Lean. Do not build a proof-interaction layer of our own:
   - Evaluation: the Python package runs `#eval`/`decide` through **LeanInteract** now, and through **Nerodia** once it matures, so verdicts come from compiled Lean and not a Python reimplementation.
   - Proof work: document how to point **lean-lsp-mcp** (now) or **Lean Beam** (once it ships with Lean) at a lexcore checkout. `AGENTS.md` already gives the hard rules ("never write legal text or a hash yourself"). Add a lean-lsp-mcp section and an `llms.txt`, as carveout has. Verso Blueprint ships its own agent skill ([repo](https://github.com/leanprover/verso-blueprint)), which can be reused.
   - Optional: a `lean_loogle`-style tool that uses self-hosted Loogle over `Lexcore` (see [discoverability](discoverability-community.md)).

## lexcore as a benchmark and dataset

The legal side has very little evaluation data. The *Closing the Loop* paper argues that formally verified law can serve as an RL reward signal ([arXiv 2606.23913](https://arxiv.org/pdf/2606.23913)), but it has no shared benchmark. lexcore can supply one:

| Task | Input | Checked by |
|---|---|---|
| **Autoformalisation** | verbatim provision text + hash + lexcore's core API | Type-checks, and verdicts agree with the reference encoding on a hidden scenario set |
| **Scenario verdicts** | provision(s) + a fact pattern in natural language | The reference `Pack.verdict` result (yes/no/unknown) |
| **Consistency proofs** | statements such as "exemption sets X and Y are disjoint" with `sorry` | Kernel. No `sorryAx` and only the allowed axioms (axiom audit) |
| **Observation retrieval** | a question about an interpretive choice | Gold observation IDs |

Design rules:
- **Split by jurisdiction and by version date**, so models cannot memorise the test set from the public repo. Keep a **held-out set** out of the public repository. Contamination is the main risk for any public Lean benchmark.
- Publish task files in a format the existing harnesses read: REPL commands for Kimina and LeanInteract, and theorem-with-`sorry` files for Pantograph and LeanDojo-v2. Every major prover pipeline can then run it unchanged.
- Version the benchmark alongside lexcore releases and pin its toolchain, as Palomar pins toolchains per entry ([about](https://palomar-registry.org/about.html)).
- Tracing with LeanDojo-v2 or Pantograph produces (state, tactic) pairs from lexcore's `Theorems`/`Lits` proofs as a training set. The corpus is small, but its domain is new to these models.

**Plan.** Now: a lean-lsp-mcp section in AGENTS.md ([#69](https://github.com/esploro-group/lexcore/issues/69)), and the lexcore MCP server with lookup only ([#70](https://github.com/esploro-group/lexcore/issues/70)). Next: verdict evaluation via LeanInteract ([#74](https://github.com/esploro-group/lexcore/issues/74)), plus benchmark v0 for UK only with a held-out split ([#75](https://github.com/esploro-group/lexcore/issues/75)). Later: a benchmark across jurisdictions, a Nerodia binding and Lean Beam integration once it is distributed with Lean ([#80](https://github.com/esploro-group/lexcore/issues/80)).
