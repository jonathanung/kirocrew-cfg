---
name: warden-formal-verification
description: Review a PR whose fix comes from a formal proof. Use for a Formal Verifier draft or any PR that cites a theorem, lake build, or fv_audit. Checks the claim against the theorem, then runs the warden checklist.
version: 2.0.0
triggers: warden formal verification, formal verification review, proof PR, Formal Verifier, lake build, fv_audit
---

# Warden: proof PR review

Use this when the fix was proved before the PR. A package skill wins on a clash with `warden`. This file wins on a clash about the proof.

Reviews stay local. Do not post, reply, approve or publish.

## Loop

Follow `warden-core` for the loop, the gotchas, and the publish gate. Tool steps stay in `warden`. Both main reviewers run the `warden` checklist (and the package checklist, when there is one) plus the proof table below. Descriptions follow `for-warden`.

Publish gate: the one in `warden-core`, plus one item: the proof table has no gap.

## Proof table

Run this before the package checklist. A clear miss is BLOCKING.

| Check | Flag when |
|---|---|
| Claim | The description's result is wider than the theorem. "Success at any time" is wrong when a later check can still fail. Name the exact conditions the theorem covers. |
| Model | The model is not the code at the PR commit. Linked lines point at an older commit. Or a theorem says success while the model skips a check the code still runs. Say which checks are left out. |
| Axioms | The proof has `sorry`, `native_decide`, or an axiom other than `propext`, `Classical.choice` and `Quot.sound`. |
| Recheck | How to test has no command a reviewer can run (`lake build` and `fv_audit`), or it hides the real theorem count and the axiom list. |
| Tests | A counterexample the proof names has no test in the PR that fails on the old code. A harness that is not in the diff does not count. |
| Other behaviour | The description says nothing else changes, but a path that used to throw now reaches a later check or a later error. Name that path. |
| Unproved input | An input the new path can see is missing from the model and from the tests, and the description does not say it is unproved. |

A common gap: removing an early guard (a timeout, a status check) lets later checks run that the guard used to hide. Those checks now return their own errors. If the model leaves them out, the description must say so, and a test should reach each one.

## Description checklist

Run the `for-warden` section 6 self-check. Also flag:

- A result sentence that is wider than the theorem.
- How to test has no proof recheck command.

## Output

```
VERDICT: PASS | CHANGES_REQUESTED
PRINCIPLES: readable OK|file:line · maintainable OK|file:line · scalable OK|file:line · extendable OK|file:line
PROOF: claim OK|gap · model OK|gap · axioms OK|gap · recheck OK|gap · tests OK|gap · other-behaviour OK|gap · unproved-input OK|gap
BLOCKING
1. [BLOCKER|MAJOR] [category] file:line -- what is wrong. Fix: <fix>.
NON-BLOCKING
1. [MINOR|NIT] ...
DESCRIPTION GAPS
- <missing item>
```

PASS only when there is no BLOCKER or MAJOR, and every PROOF cell is OK or the description says that cell is unproved.
