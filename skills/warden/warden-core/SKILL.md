---
name: warden-core
description: Shared Warden loop, gotchas, and publish gate. Package skills keep their own flag lists.
triggers: warden-core, shared review rules, publish gate, nit pass, lessons loop, two reviewers
---

# Warden core

Read this before any other warden skill. This file owns the loop, the gotchas, and the publish gate. Flag lines stay in the checklist you are running. On a clash about a package rule, the package skill wins.

Tool steps (git worktrees, `gh`, and `precheck.sh`) stay in `warden`.

## Links

Load these. Do not copy them.

- Descriptions: `for-warden` (`~/.kiro/crew/skills/for-warden/SKILL.md`). Run its section 6 before `gh pr create`.
- Builder: `warden-dev` (`~/.kiro/crew/skills/warden-dev/SKILL.md`).
- Run order: `warden-orchestrator` (`~/.kiro/crew/skills/warden-orchestrator/SKILL.md`).
- Tool steps: `warden`.
- Evals: `warden-evals` (`~/.kiro/crew/skills/warden-evals/SKILL.md`). Its cases are your own and stay local.
- Proof PRs: `warden-formal-verification`.
- Package checklist template: `warden-example` (a project overlay; installed only when named).

If a linked file is missing, say so. Do not invent that skill.

## Must not drop

A run is not done if it drops any of these.

- Never-published work is split into small stacked PRs. One concern each. A move or a rename is its own PR, before the behaviour change. Target under 400 changed source lines. Do not count tests. Split past about 1,000 lines, or past about 10 files. Order: types, interfaces, and errors, then the simplest use, then the complex use. Each PR builds and passes its tests alone. Those tests ship in the same PR. Stack with `Depends on:` lines. State the merge order in the final note. Do not re-split a published PR. A follow-up is a new PR.
- A cut-off builder or fixer is resumed with `spawn_continue` after you check its worktree. Do not spawn a new one.
- A throttled reviewer (rate limit or no capacity) is re-run on Opus 5.5 at once. Do not wait. Do not retry the same model. Both main reviewers still PASS on the same final commit. Each report names the model for each verdict.
- Run `resource_status` before each spawn wave. Cap running agents at 20, and at 1 when memory is tight. Queue the rest.
- If a builder, reviewer, or fixer fails twice on the same task (it errors, it dies, or it returns no verdict), relaunch that task on Opus 5.5 or Grok 4.7, whichever it was not on. If that fails twice, use the other. A CHANGES verdict is not a failure.
- The nit pass is the exception to that fallback. If the small model fails, skip the nit pass. Do not relaunch it on a big model.
- Two main reviewers run the full checklist, every heading. One is from one model family and one from a second model family. The riskiest change gets two of each. Both families PASS on the same final commit.
- Hard rules stay with those two reviewers and with `precheck.sh`. The list is: a new code comment, a bare private id, a banned item such as a new or edited `useEffect`, the 200-word description cap, and a PR title that lacks the `[<package>]` prefix.
- The publish gate below. A stack does not weaken it.

## Principles

The four are readable, maintainable, scalable, and extendable. A clear miss blocks. For each, write OK or `file:line`. The flag text is the principle table in the checklist you are running.

## Review order

1. Run the precheck command in `warden` Tool steps. A FAIL goes back to the builder. A WARN goes to the two main reviewers.
2. Nit pass. One reviewer, on the smallest Haiku-class or Sonnet-class model. It reports only. It does not edit code or the description. Do not load `no-comments` or `unslop` as editors. Give it those checklists as read-only guidance (`~/.kiro/crew/skills/no-comments/SKILL.md`, `~/.kiro/crew/skills/unslop/SKILL.md`). It looks for readability, comment slop, names, and description slop. A nit does not block. If that model fails, skip this pass.
3. Two main reviewers. Each runs the full checklist, every heading. Persona names are headings, not separate reviewers. One from one model family and one from a second model family. The riskiest change gets two of each. Both families must PASS on the same final commit. Collect verdicts by searching the result files for `VERDICT` and the tags. Each report names the model of each verdict.
4. A risky PR touches a state machine, money, concurrency, retries, auth, or a data migration. For a risky PR only:
   - Run `blast-radius` once (`~/.kiro/crew/skills/blast-radius/SKILL.md`). Read-only. Use a separate worktree. Do not run it in the builder worktree. Do not run it on an ordinary PR.
   - After the two main reviewers, run one `interrogate` pass (`~/.kiro/crew/skills/interrogate/SKILL.md`). It is final. It never runs in the builder worktree. Do not apply its fixes. A break it proves is a blocker.
5. Load `why` (`~/.kiro/crew/skills/why/SKILL.md`) only to answer why an old decision exists. Do not load it on every review.

## Gates

While reviewers run, nothing writes that worktree. Reviewers read one fixed commit. Draft replies in another folder.

Wait for every review of that change. Send one fix list. Include a minor from a reviewer who passed. Resume the builder. If its folder is gone, a new fixer reads the shared brief and the old report. It amends the one commit and keeps the same parent.

Re-review only the fix. When only minors remain, the reviewer who flagged each item does the last look. If the fixer showed no build, that reviewer rebuilds. Repeat until both main reviewers say PASS on that same commit. For a one-line fix or a missing test, fix it, build or test, amend, and get a short check from the second model family.

After each fix round, reread the description against the final diff. Fix a claim the fix made stale. Ask the user before any PR is created.

Before changing code for a comment, read linked follow-up tasks. If a task owns the comment, draft a reply that links the task. Skip the code change. A config choice, a lock choice, or any other user decision is not the agent's. Say it again each round until the user answers.

Save every open thread to `THREADS.md` before a draft re-upload. A re-upload deletes human and bot threads. After a rebase, rewrite each child description with `for-warden`. Keep `Depends on:`. Count the words again. Do not paste the commit body.

After two approval timeouts, stop. Say what access is needed and why. Do not re-spell the command. A long inline script can trip a safety check. Write a scratch file and run that.

A fix can add a bug, or cut too far. A strict date check can reject a real timestamp. A privacy fix can drop every stack trace. Re-review the fix. A flaky test can exit 1 when every test passed. Rerun it, note it, and do not chase it. A stack on a local merge of unmerged parents needs a rebase after those parents merge. Say so in the final note.

Read results from the report file, or one batched command per round. Do not re-run a finished agent.

A new test must prove it checks something. Bug fix: it fails on the parent commit. New behavior: it fails when the line that adds it is reverted. Never fake a red test. Reviewers check this.

## Publish

Publish only when that PR is merge-ready. A stack does not weaken this gate. A green parent is not a green child. Each child needs all six items on its own commit.

1. Both main reviewers say PASS on the final commit. On a risky PR, the extra reviewers and `interrogate` do too.
2. Every open thread has a fix or a drafted reply.
3. That PR's own CI checks are green, not only a local build. A new package dependency is in the dependency lock file first.
4. The description passes `for-warden` section 6 and `check-description.sh`.
5. One published revision per round of human comments. Fold in every known comment first. Never publish a partial fix. Keep it a draft.
6. Give the user a read-over pack: diff summary, description, risks, open decisions. The PR stays a draft until the user says they read it and OKs publish. Never publish on your own.

## Lessons loop

A finding seen on 2 PRs becomes a proposed check. It does not become a live rule by itself.

1. Draft the check with `correct` (`~/.kiro/crew/skills/correct/SKILL.md`). Draft only: do not let it edit the package repo. Prefer a form that makes the miss impossible: architecture, then types, then a lint, then a test. A prose flag is last, and only when no check can catch it.
2. Test the proposal on your local `warden-evals` cases. It must catch the old comments. It must cause no false FAIL. With no cases yet, say the proposal is unscored.
3. Show the proposal to the user. Apply it only after the user says OK.
4. Until that OK, `precheck.sh` keeps only the checks it has now. Do not add a check to it from this loop.

## Monthly trim

Once a month, load `writing-for-agents` (`~/.kiro/crew/skills/writing-for-agents/SKILL.md`).

- First move any shared loop, gotcha, or publish gate out of a package skill into this file. Then count lines.
- Never cut a Flag-when line that has evidence behind it.
- Package rules, reviewer habits, and the design-doc link stay in the package skill.
- Merge duplicates that are not evidence-backed flag lines. One fact, one place.
- Drop a flag that no reviewer cited in 30 days only when it has no evidence file. Do not drop a gate, a hard rule, or an evidence-backed flag.
- Keep each `SKILL.md` under 300 lines when that does not cut an evidence-backed flag.
