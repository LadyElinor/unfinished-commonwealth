import Lean

open Lean Elab Command

/-- Inspect compiled declarations in the named modules. Check the transitive
kernel dependencies of every theorem, including private and generated proofs. -/
elab "#audit_proofs " modPrefix:ident : command => do
  let env ← getEnv
  let mut checked := 0
  for (mod, data) in env.header.moduleNames.zip env.header.moduleData do
    if modPrefix.getId.isPrefixOf mod && mod != `Commonwealth.ProofAudit then
      for info in data.constants do
        if info.type.hasSorry || (info.value? true).any Expr.hasSorry then
          throwError "unfinished proof in {info.name} ({mod})"
        if info.isAxiom then
          -- The compiler emits unsafe, sourceless implementation stubs for
          -- specialization. Authored axioms and proof claims are never stubs.
          let authored := (← findDeclarationRangesCore? info.name).isSome
          if !info.isUnsafe || authored || (← liftTermElabM (Meta.isProp info.type)) then
            throwError "authored axiom {info.name} ({mod})"
        if info.isTheorem then
          let axioms ← collectAxioms info.name
          let unexpected := axioms.filter (fun a => ![`propext, `Quot.sound, `Classical.choice].contains a)
          unless unexpected.isEmpty do
            throwError "{info.name} ({mod}) depends on unapproved axioms: {unexpected}"
          checked := checked + 1
  if checked == 0 then
    throwError "no proofs found in imported modules under {modPrefix.getId}"
