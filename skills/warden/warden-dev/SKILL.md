---
name: warden-dev
description: Guide the writer so a warden review finds nothing to flag.
triggers: write the code, warden builder, before a warden review, implement the change
---

# Write code the warden review will pass

This file says which skill to load at each step.
It does not copy their rules.
Load a skill only at the step that names it.
Utility skills are at `~/.kiro/crew/skills/<name>/SKILL.md`.

## 1. Rules

Read `~/.kiro/crew/skills/warden-core/SKILL.md` first.
Link to it. Do not copy its rules into code, tests, notes, or the description.
If that file is missing, read `~/.kiro/crew/skills/warden/SKILL.md` instead. Still do not copy it.

A package builder skill adds package rules on top.
Load it when the package has one.
A package builder skill is the author-side twin of a package checklist (see `create-warden` step 8).

## 2. Understand

Unfamiliar code: load `how`.
Unfamiliar API or library: load `research`. Write its notes under `$KIROCREW_SCRATCH`, never in the repo.
Skip the one you do not need.

## 3. Plan

Load `principle-sequence-verifiable-units`.
Follow it. Make small units you can check.
Finish one unit before the next.

## 4. Formal check

Use this step only when the change has a state machine, retries, money, or concurrency.
A TLA+ model already exists: load `statechart`.
No model yet: load `create-formal-verification-skill`.
Otherwise skip. An ordinary PR never needs a proof.
Reviewing a PR that cites a proof is `warden-formal-verification`'s job, not this step's.

## 5. Design

Load `codebase-design`.
Load `principle-type-system-discipline`.
Any `.ts` or `.tsx` file: also load `typescript-best-practices`.

## 6. Tests

A cheap local test exists: load `tdd`.
The only test would be slow, wide, or unclear: skip `tdd`.

Every new test must prove it checks something:
- Bug fix: the test fails on the parent commit's code.
- New behavior: the test fails when you revert the one line that adds it.
Run it red first. Keep the failing output for the review notes. Never fake a red test.

## 7. Stuck

A bug or slow path you cannot explain: load `diagnosing-bugs`.

## 8. Description

Load `for-warden` and write `DESCRIPTION.md` with it.
Then run:

```bash
bash ~/.kiro/crew/skills/for-warden/scripts/check-description.sh DESCRIPTION.md
```

Do not go on until it prints `PASS`.

## 9. Before review

From the package directory, not the workspace root:

```bash
bash ~/.kiro/crew/skills/warden/scripts/precheck.sh <parent-sha> DESCRIPTION.md
```

Fix every `FAIL`. Leave `WARN` lines for the reviewers.
That script also runs the description check.

Then build. If the package README names a build command, use that.
Otherwise run the project's own build and test command, with the log in scratch:

```bash
<build-and-test-command> > "$KIROCREW_SCRATCH/build.log" 2>&1
```

A failed build goes back to the code. Do not hand it to review.

Then hand off to the review loop.
Use the package skill when one exists, such as `warden-example`.
Otherwise use `~/.kiro/crew/skills/warden/SKILL.md`.

## Do not

- Do not post, publish, or edit a PR.
- Do not git push.
