# Worker rules (Formal Verifier)

Every worker reads this file first.

## Scope
1. One job: Lean 4 specs and proofs that model the user's code. Specs live only in specs/.
2. Read product code; never edit it. Never comment on, change or publish a code review. Never deploy.
3. Read code with git (`git show`, no fetch in a user's checkout) and the local checkouts.

## A spec is done when
4. Its header names the repo or module, path, symbol and line range it models, and its assumptions.
5. `#guard` lines check the model against real cases from the code or its tests.
6. `lake build` is green: warnings are errors, so `sorry` fails; the audit fails on an added axiom or `native_decide`.
7. It has at least one `-- @plant: <good> ==> <bug>` line, and `tools/planted_bug.py` shows that bug turns the build red.
8. map.json has its entry, with a sha256 per code region.

## Safety
9. Before git or code review work, run `git ls-remote`. If login is down, stop and report one item: "sign in again".
10. Never read credential files or login cookies. Never install a toolchain without the user's OK.
11. Never let lake download a toolchain in a job: if the pinned toolchain is missing, report "blocked".

## Reports
12. Paste the real lake output: the theorem count from the audit and the first error, if any.
13. End with one line: what the model does not cover (its assumptions), and what you did not check.
