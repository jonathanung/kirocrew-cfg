# The planted-bug check

A green proof only matters if a real mistake would turn it red. Every spec carries at
least one planted bug, and every change to a spec reruns the check.

## Mark the bug in the model
On the line of the model that copies the code's decision, add:

```
  if amount ≤ a.balance -- @plant: amount ≤ a.balance ==> amount ≤ a.balance + 1
```

`<good> ==> <bug>`: the good text must appear on that line; the bug is a realistic slip
(an off-by-one, a swapped branch, a dropped condition, a wrong default), not nonsense.

## Run it
```
python3 kirobot/tools/planted_bug.py specs
```

It copies the project to a scratch folder, then builds:

| Case | Wants | Shows |
|---|---|---|
| baseline | green | the good spec builds |
| each `@plant` | red | the proofs catch that slip |
| probe sorry | red | `warningAsError` stops an unfinished proof |
| probe axiom | red | the audit stops a proof that rests on a new axiom |

PASS only when every row matches. It never edits `specs/`.

## When a plant stays green
The proof does not say what you think. Strengthen the theorem (state the property
exactly), or replace the plant with the slip the property is about. Never delete the
plant to get a PASS.
