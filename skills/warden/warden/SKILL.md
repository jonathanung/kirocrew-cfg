---
name: warden
description: Warden tool loop and the generic full checklist. Read warden-core first. Two reviewers run every heading.
triggers: warden, let warden handle, spawn review agents, two-family reviewers, review until PASS, you know the drill, create draft PRs, unpublished drafts, review rounds
source: auto
---

# Warden

Read warden-core first (`~/.kiro/crew/skills/warden-core/SKILL.md`). It owns the loop, the gotchas, and the publish gate. This file is the tool loop and the generic checklist.

## When to use

Use this when the user wants changes built by sub-agents and reviewed until the reviewers pass, before any PR exists. Also use it for one fix pass on an existing PR, before a new revision is published.

If a package skill exists (`warden-<package>`, for example `warden-example`), both reviewers run that checklist too. The package skill wins on a clash. These tool steps still run.

When `warden-dev` exists, builders load it too. These steps still apply.

## Must not drop

A run is not done if it drops any of these. The full text is in warden-core.

- Never-published work is split into small stacked PRs. One concern each. A move is its own PR.
- A cut-off builder or fixer is resumed with `spawn_continue`.
- A throttled reviewer is re-run on Opus 5.5 at once. Both reviewers still PASS on the same final commit. Each report names the model for each verdict.
- `resource_status` before a spawn wave. Cap running agents. One at a time when memory is tight.
- If an agent fails twice, relaunch that same task on Opus 5.5 or Grok 4.7, then the other. A CHANGES verdict is not a failure. A failed nit pass is skipped, not relaunched.
- Two main reviewers run this whole checklist. The riskiest change gets two of each family.
- A stack does not weaken the publish gate. The child stays a draft until its own CI checks are green, the user has the read-over, and the user OKs that child.

## Tool steps

1. Split new work as warden-core says. Put items that touch the same files in one builder, so builders do not clash.
2. Give each builder a fresh git worktree, named `NEW-<change>`, from the right parent. The parent is the main branch, or the parent PR's branch. Never edit an existing PR worktree.
3. Write one shared brief. Point every agent at it. The brief says:
   - Commit on this machine only. One commit per change.
   - No `gh pr create`, no push, no publish, and no PR comments.
   - Build and test before the report.
   - Write `REPORT.md` with the commit id, the test counts, and anything left undone.
   - Builders load the package authoring skill when one exists.
   - Both reviewers run every heading of this checklist, and of the package checklist when there is one.
4. Spawn the builders in parallel. As each finishes, report the commit, the test count, and anything notable.
5. Before any reviewer, from the builder's package, run:

   `bash ~/.kiro/crew/skills/warden/scripts/precheck.sh <parent-sha> DESCRIPTION.md`

   The script checks the whole repo from any folder. A `.tsx` change needs a screenshot in the description. A FAIL (exit 1) goes back to the builder. A WARN goes to the reviewers. The script also runs the `for-warden` description check. Do not add checks to this script until the user OKs a lessons-loop proposal (warden-core).
6. Run the nit pass, then the two main reviewers, as warden-core Review order says.

## Create the drafts

Do this only after the user agrees.

- Write the description with `for-warden`. Run its section 6. Then run `bash ~/.kiro/crew/skills/for-warden/scripts/check-description.sh DESCRIPTION.md`. Do not run `gh pr create` until it prints PASS.
- Create the first draft. Read it back. Confirm it is a draft (not ready for review). Then create the rest.
- In a repo with more than one branch, check out each branch before you create its PR.
- When PR numbers exist, replace a placeholder cross-reference with the real id.
- Put `Depends on:` and the AI-assisted note on the last lines, as `for-warden` says.

## Final note

Give a table: the change, the PR, and what it stacks on. Add deploy order, risks to check after deploy, rebase needs, and the publish choices. Do not publish until the warden-core publish gate passes for that PR. Reviews stay local. Do not post, reply, or publish them.

# Checklist

Both main reviewers run every heading below. A heading is not its own reviewer.

### Before the diff

- List the CI checks on the PR. A failing merge-blocking gate (coverage, size, or dry run) is finding 1.
- If the PR is stacked, read the parent PR and its comments.
- Read the package rules: steering files, the AI review bot's config, and the style of neighbouring files.
- Read outside the diff: sibling functions, callers, and the other service's real config.

### Principles

A clear miss blocks. Say OK or `file:line` for each.

| Principle | Flag when |
|---|---|
| Readable | A reader must open another file to know why a line exists. Names hide the unit, encoding, or sign. A function does two jobs. A comment exists where a name, a type, or a test could carry the meaning (see Nits). An optional field, error type, or fallback path does not say when it happens and who causes it. A coined term is used where a common one exists. Two names look alike and nothing says how they differ. A one- or two-letter name is used outside a one-line lambda. |
| Maintainable | One change (a host, an id, a limit, a rule) needs edits in more than one place. Logic is copied from a sibling. Tests re-type literals. A fix covers one function and leaves its twins. |
| Scalable | A loop over remote pages has no cap. Work grows with the data and has no bound (N+1 calls, unbounded lists). Shared limits are treated as per-caller. Logs grow per item instead of per request. |
| Extendable | Adding the next stage, region, operation, or field means editing many switches. Config is keyed by one dimension when there are two. An API shape blocks an additive change. |

### Correctness

- Flag a value whose display and its colour, sign, or label come from different forms of it.
- Flag a guard fixed in one function but not in its siblings.
- Flag a commit that says it fixes a bug when no hunk changes the expression for that bug.
- Flag a string that holds a fixed set of values (status, type, stage, kind). Use an enum or a string-literal union. Flag a compare to a raw string where an enum already exists.
- Flag a date or a number compared as a raw string. Flag `Date.parse` or `Number(...)` with no NaN check.
- Flag `||` where `0` or `""` is valid.
- Flag JSON parsed before the HTTP status is checked.
- Flag a workaround for bad data from another service when the source could be fixed. Prefer the source fix, or link its issue or PR and say why both are needed.
- Flag a use of an optional field with no null test.
- Flag a pagination loop with no hard cap, or one that tests the token with `!= null` instead of "not blank".
- Flag `throw` turned into skip or `return null` with no log of the record id, no count to the caller, and no metric.
- Flag a swallowed exception with no reason a reader can see: a clear name, a log line, or a line in the description.
- Flag client-controlled input that can cause a 500 instead of a 400.
- Flag a silent fallback to a first item or a default (`ids[0]`). Fail, or log and count, and say when it happens.

### Design: SSOT

- Flag the same host, id, resource name, route, or limit typed in two files, source or test.
- Flag tests that re-type a literal the code defines.
- Flag a local map that duplicates an existing exported one.
- Flag a generic helper (a parser or a formatter) inside a feature file. Move it to a shared module.

### Design: environments and regions

- Flag an environment map where a test or staging environment reuses production values with no proof from the owning system.
- Flag config keyed by environment only when the system also varies by region.
- Flag `""`, `0`, or `null` meaning off, with no test.
- Pin the full config matrix in tests, not only the changed cells.

### Alarms

- Flag an alarm with no owner or no action.
- Flag logs that print a whole request or entity. Log the id.
- Flag a sensitive id logged in clear text with no stated reason.

### Design: API docs

Treat doc text as code. Flag an order with no direction. Flag a time with no zone or granularity. Flag a string that holds a date or money with no format. Flag a new required member.

### Tests

- Flag a bugfix with no test that fails on the old code.
- Flag a new branch (`if`, `catch`, or an early return) with no test that reaches it.
- Flag a test that only renames a sibling test.
- Ask for mutation proof: what broke, and which test failed. A bug-fix test fails on the parent commit. A new-behavior test fails when its line is reverted.

### Security

- Flag auth or permission config with no test that pins the exact mapping.
- Flag a field made public only for tests.
- Flag a link or redirect built from request input.
- Flag a wildcard or a reflected CORS origin used with credentials.

### Nits

Hard rules below block. The two main reviewers and `precheck.sh` own them. The nit pass only reports.

- Flag every new code comment. Keep one only when a reader would almost surely break the code without it, and a name, a type, or a test cannot say it. If it fits the description, move it there. If it does not fit, drop it. A license header and a public API doc comment may stay.
- Flag any private id or label a reader cannot look up, in code comments, test names, commit messages, or the description: "A27", "Defect 4", "Design 3.6", "item 5". Delete the reference and say what the code does. An issue or PR id is allowed only as a full link, and the text must make sense without opening it.
- Flag a one- or two-letter name outside a one-line lambda.
- Flag two names that look alike and nothing says how they differ.
- Flag a comment that restates the next line.

### Design: structure

- Flag a new component, table, hook, or helper when the package already has a shared one that does the job. Search the package first. Reuse it and keep its old callers working.
- Flag pure logic inside a UI component.
- Flag a bugfix that also changes a default, a limit, or an unrelated path. Split it, or call it a contract change.
- Flag a style that differs from the package, with no reason in Alternatives & Tradeoffs.
- Flag a PR whose code is a stub waiting on a dependency that is not in the dependency lock file. Keep it local until the dependency lands.

### Description and commit

Load `for-warden` and run its section 6. Do not copy it. Each content item is one line. Flag each miss as a description gap. Over 200 words outside code blocks blocks, unless the extra length is truly needed. The reviewer writes that reason. Commit text and the PR title use `for-warden` sections 8 and 9. A miss there blocks.

Flag a missing item. Put it in the `for-warden` section that owns it. Do not add a heading.

| Item | Section |
|---|---|
| Before and after, per case | What changed |
| What callers get on a new failure path | What changed |
| What was not changed, and the follow-ups | Alternatives & Tradeoffs |
| The one unchecked assumption, and its blast radius | Alternatives & Tradeoffs |
| Build and test result, and the mutation evidence | How to test |
| For a stack: merge order, and the check after deploy | How to test |
| `Depends on:` and the AI-assisted note | Last lines, after the four sections |

Also flag a UI change with no before-and-after screenshots and no note on how to take them. Flag a screenshot whose image does not show what its caption claims. Open every image. Flag an edge-case test with no line on when a real user hits it. Flag STE100 compliance under 95%. Flag test output that is not real, or a reason with no source.

Flag a commit message that is longer than the description, a copy of it, or one with headings, tables, or test output. Flag a PR title that does not start with `[<package>]`, the exact repo or package name.

### Process checks

- One commit per PR.
- The base commit is on the destination branch, or the description says why not.
- Report source lines versus test lines on a large PR. Suggest a split along the dependency graph past about 1,000 lines.
- A stack does not weaken the publish gate. Each child needs its own green CI, its own read-over, and stays a draft until the user OKs it.

### Output

```
VERDICT: PASS | CHANGES_REQUESTED
PRINCIPLES: readable OK|file:line · maintainable OK|file:line · scalable OK|file:line · extendable OK|file:line
BLOCKING
1. [BLOCKER|MAJOR] [category] file:line -- what is wrong. Fix: <fix>. Precedent: <file> (if any).
NON-BLOCKING
1. [MINOR|NIT] ...
DESCRIPTION GAPS
- <missing item>
```

PASS only when there is no BLOCKER and no MAJOR. Reviews stay local. Never post, reply, or publish.
