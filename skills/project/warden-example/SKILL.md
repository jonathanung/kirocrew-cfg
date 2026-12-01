---
name: warden-example
description: Template for a project overlay on the warden checklist, shown on a made-up project (Bookshelf). Copy it, rename it warden-<your-package>, and replace every line with Flag-when rules mined from your own reviews (see create-warden). Read warden-core first.
triggers: warden example, project overlay template, package checklist template, example review skill
---

# Warden example (template)

Read warden-core first (`~/.kiro/crew/skills/warden-core/SKILL.md`). It owns the loop, the gotchas, and the publish gate. Then run the tool steps in `warden`. This file is a package checklist. Both main reviewers run every heading below, on top of the `warden` checklist. On a clash with `warden`, this file wins.

Bookshelf is made up: a web app (`BookshelfWeb`) and its API (`BookshelfApi`). Every rule below is an example of the shape. In a real overlay, every line traces to a real review comment, and the evidence stays in your own private notes, not in a shared skill.

## Must not drop

A run is not done if it drops any of these. The full text is in warden-core.

- Never-published work is split into small stacked PRs. One concern each. A move is its own PR.
- A cut-off builder or fixer is resumed with `spawn_continue`.
- A throttled reviewer is re-run on a second model at once. Both reviewers still PASS on the same final commit. Each report names the model.
- `resource_status` before a spawn wave. Cap running agents. One at a time when memory is tight.
- If an agent fails twice, relaunch that task on another model. A CHANGES verdict is not a failure.
- Two main reviewers run the full checklist. A stack does not weaken the publish gate.

## Checklist

Add a package line only when it adds a detail the `warden` checklist lacks.

### Correctness
- Flag when a due date is compared as a string instead of a parsed date.
- Flag when a fine is shown in one place as cents and in another as dollars.

### Design: SSOT
- Flag when the loan period (14 days) is typed in both `BookshelfApi` and `BookshelfWeb`.

### Design: environments
- Flag when the staging catalog URL is assumed to equal the production one.

### Tests
- Flag when a renewal test covers only the happy path and the code has a "max renewals reached" branch.

### Security
- Flag when a member id from the request picks whose loans are returned, with no owner check.

### Description and commit
- Flag when a PR title does not start with `[BookshelfWeb]` or `[BookshelfApi]`.

### Bot triage

Say this once. Do not turn bot noise into flag lines.

| Output | What to do |
|---|---|
| Coverage bot "no coverable lines" on a test-only PR | Noise. |
| Lint bot rule from the package's own lint config | Real. Check it. |

### Design-doc link

Link the package design doc here and tell reviewers to read it. Do not paste it.

### Reviewer habits

Aliases only, never names.

| Alias | Asks |
|---|---|
| reviewer-a | A test for every new branch. |
| reviewer-b | One source for each limit. |

## Output

Use the `warden` output. Add a `BOT TRIAGE` line when this package has a bot table.
