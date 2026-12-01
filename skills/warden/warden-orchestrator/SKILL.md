---
name: warden-orchestrator
description: Run many warden loops at once, one per PR, and keep plan, split, dispatch, stack, replies, lessons and publish in order.
triggers: warden orchestrator, many PRs at once, fan out warden, stack of PRs, run the warden loops
---

# Warden orchestrator

Use this when more than one PR must move at the same time.

This file is the order of work. It does not hold the review rules, the builder steps, or the publish checklist. Those stay in the skills named below. Point at them. Do not copy them.

One PR is not this skill. Use `warden`, or that package's own warden skill.

## Read first

Load these three before Plan. Load any other skill only at the step that names it.

| Skill | Where | What it owns |
|---|---|---|
| warden-core | `~/.kiro/crew/skills/warden-core/SKILL.md` | Shared principles, model fallback, spawn caps, publish gate |
| warden-dev | `~/.kiro/crew/skills/warden-dev/SKILL.md` | How one builder writes one change |
| warden | `~/.kiro/crew/skills/warden/SKILL.md` | One loop: build, review, draft PR |

If `warden-core` is not on disk yet, read `warden` for those gates.

A package that has its own warden skill is the loop for that package. `warden` says when to pick it.

Planning skills live at `~/.kiro/crew/skills/<name>/SKILL.md`.

## Plan

Run these in order. Do not start Split while a step is still open.

1. Load `in-your-own-words`. Restate the goal in your own words. Stop until it matches what the user asked.
2. Load `research` when an API, a service, or prior work is unknown. Save the notes under `$KIROCREW_SCRATCH`.
3. Load `grilling`. Stress-test the plan. Wait until its open questions are answered.
4. Load `figure-it-out` when the work is large, has many parts, and no narrower skill fits. Skip it when the shape is already small and clear.
5. Load `to-questionnaire` only for a decision the user must make and you cannot look up. Do not make that decision here.
6. Formal check. Do this only when the change is a state machine, retries, money, or concurrency. Otherwise skip it.
   - A bad path through states: load `statechart`.
   - A property the code must hold (retries, money, concurrency): load `create-formal-verification-skill`.
   - Load both only when both risks are real.

## Split

- Small stacked PRs. One concern each.
- Order them by dependency. The PR that others need comes first.
- One PR owns each shared file. Two open PRs must not edit the same file. If they would, merge them into one PR, or make the second wait.
- How big a PR may be, and when not to re-split a published PR, stay in `warden`.

## Dispatch

- One warden loop per PR. The loop is `warden`, or the package skill that `warden` names.
- Point every loop at one shared brief. The brief's hard rules are the ones in `warden-core`.
- Before each wave, check host resources. Cap how many agents run at once. The cap numbers live in `warden-core`. Queue the rest.
- Start a child loop only after its parent has a commit to stack on.
- If an agent is cut off, resume it the way `warden-core` says. Do not start a new agent for that same job.
- Follow the model fallback rules in `warden-core`.

## Track

- Load `show-me-your-work` when the run starts. Keep one decision log. One row per decision: what, why, evidence, result.
- Load `ketchup` when you give status. Say what changed. List each item that waits on the user, with what they need in order to decide.
- Keep the log local unless a reviewer needs the trail.

## Stack gate

- Track each PR's parent.
- A child stays unpublished until its parent's CI checks are green. A green local build is not enough.
- When a parent changes, rebase each child before that child's next review.
- After a rebase, the loop skill rewrites the child description. This skill does not.

## Replies

- Load `reply-like-me` for the style of a reply to a human review comment. The content comes from the warden loop's findings and the package authoring skill.
- Keep every draft in one folder per PR. Posting waits on the user. See Limits.

## Lessons

After each review round:

1. List findings that showed up on 2 or more PRs.
2. Load `correct` to draft a check that fails on the old mistake. Draft only.
3. Run the draft against your local `warden-evals` cases. It must catch the old comments and add no false FAILs. With no cases yet, say the proposal is unscored.
4. Send it to the user as a proposed skill change. Change `precheck.sh`, a lint or a skill only after the user's OK.
5. Keep one precheck script: `~/.kiro/crew/skills/warden/scripts/precheck.sh`.

A finding on a single PR stays in that PR. It does not become a suite rule.

## Publish

Follow the publish gate in `warden-core`.

The user reads the PR before it is published.

A child PR must also pass the stack gate.

## Metrics

Each round, read these three numbers for this round's PRs from the forge (`gh`, read-only), and add them to the round's decision-log row:

- Median count of published revisions per PR.
- Share of reviewer runs whose verdict is CHANGES.
- Median word count of the PR descriptions.

If the row uses a longer window than this round, say so in that row. Do not write target numbers in this skill.

## Limits

- Do not post a review reply unless the user says to post it.
- Do not publish a PR from this skill. A loop may create an unpublished draft only after the user says yes, and only inside that loop's own steps.
- Do not edit a PR's code or description from this skill. The loop does that in its own worktree.
- Do not `git push`.
- Put scratch files under `$KIROCREW_SCRATCH`, not `/tmp`.

## Not in this file

- Principles, the review checklist, description shape, model fallback, and spawn cap numbers: `warden-core` and `warden`.
- How a builder writes the change: `warden-dev`.
- A package checklist: that package's warden skill.
