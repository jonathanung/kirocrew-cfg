import Lean
import Examples.RetryBudget
import Examples.LedgerDebit
import Examples.OrderStatus
/-!
Fails the build when any theorem under `FV` rests on an axiom other than Lean's standard three.
That catches `sorry` / `admit` (`sorryAx`), an added `axiom`, and `native_decide` (`Lean.ofReduceBool`).
Import every new spec module above.
-/
open Lean Elab Command

elab "#fv_audit" : command => do
  let allowed : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let env ← getEnv
  let thms := env.constants.fold (init := #[]) fun acc name info =>
    if (`FV).isPrefixOf name && info matches .thmInfo _ then acc.push name else acc
  if thms.isEmpty then
    logError "fv_audit: found no theorems under FV; the audit is not checking anything"
  for name in thms do
    let axs ← collectAxioms name
    let bad := axs.filter (fun a => !allowed.contains a)
    unless bad.isEmpty do
      logError m!"fv_audit: {name} rests on {bad.toList}"
  logInfo m!"fv_audit: {thms.size} theorems use only {allowed}"

#fv_audit
