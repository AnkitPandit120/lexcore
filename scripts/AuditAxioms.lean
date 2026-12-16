import Lexcore

/-! Axiom audit of every theorem in the library: each may depend on `propext`,
`Classical.choice` and `Quot.sound` only (never `sorryAx`, `Lean.ofReduceBool` or a new axiom).
Run from the repository root: `lake env lean scripts/AuditAxioms.lean` (CI does). -/

open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut checked : Nat := 0
  let mut bad : Array String := #[]
  for (name, info) in env.constants.toList do
    if (`Lexcore).isPrefixOf name && !name.isInternal then
      if let .thmInfo _ := info then
        checked := checked + 1
        for ax in ← liftCoreM (collectAxioms name) do
          unless allowed.contains ax do
            bad := bad.push s!"{name} depends on {ax}"
  if bad.isEmpty then
    logInfo m!"axiom audit: {checked} theorems, standard axioms only"
  else
    throwError m!"axiom audit failed:\n{"\n".intercalate bad.toList}"
