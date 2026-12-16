import Lexcore

/-! Writes `index/registry.json`: every `@[citations]` list and `@[observation]` in the library,
per module. Run from the repository root with `lexcore registry --export` (after `lake build`). -/

#export_registry "index/registry.json"
