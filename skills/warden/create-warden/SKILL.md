---
name: create-warden
description: Mine PR comments into a package checklist of Flag-when lines and bot triage. Point at warden-core for the loop only.
triggers: create warden, make a warden, new warden skill, distill PR comments, review skill from PRs, mine code review feedback, AI review bot comments, reviewer patterns, review checklist
source: auto
---

# Create a warden skill

Read warden-core first (`~/.kiro/crew/skills/warden-core/SKILL.md`). The new skill points there for the loop, the gotchas, and the publish gate. It still writes its own flag lines.

## When to use

- The user wants past review comments (people and bots such as the AI review bot, the coverage bot, and the dependency bot) turned into a review skill.
- Drafts were published, or new reviews came in, and an existing package skill needs a re-mine.

## Steps

1. List the PRs. Pull the user's PRs (open, draft, shipped, canceled). Record each status. A draft or a stale copy usually has no human comments.
2. Make a scratch notes directory. One file per PR, named `<PR-id>.md`.
3. Start one read-only subagent per PR. Check `resource_status` first and cap how many run at once (warden-core). If an agent fails twice, rerun it on Opus 5.5 or Grok 4.7. If a restart cuts one off, resume it with `spawn_continue`. Tell the agents not to post, approve, or publish. Give each the same fields for every comment:
   - Quote: what the reviewer or bot wrote
   - Reviewer: the person or bot
   - Category: testing, correctness, process, config, environment, region, API wording, duplication, description gaps, alarms, logs, security, or another bucket
   - Root reason: what in the code or the description caused it
   - Detection rule: a check that starts with "Flag when"
   - Fix: what a later commit changed, if anything
   - A closing `## Patterns` section for lessons that cross comments
4. Track until every agent finishes. Then look for failures: an empty file, an auth error (401), or "no substantive comments".
5. Add up the categories. Read every Patterns section. Rank themes by how often they appear, and by how many PRs they appear in.
6. Write the package skill as What the new skill contains says.
7. Keep the evidence private. Copy the per-PR notes into `evidence/` next to the new `SKILL.md` in your own install only. Never commit evidence, quotes, commit ids, or internal names to a shared repo. Do not put a person's name in the skill text. Reviewer habits use aliases, as `warden-example` shows.
8. You may also write an authoring skill: the same lessons as things to do before and while writing. Description shape stays in `for-warden`. Save a learning only when the user asks.
9. Report the theme counts, the repeated lessons, the gaps (PRs with no comments, comments lost when a draft was re-uploaded), and the next steps.

## What the new skill contains

The new skill starts with: read warden-core for the loop, the gotchas, and the publish gate. Then run `warden` Tool steps.

It keeps this short must-not-drop list, so the pointer does not drop the loop:

- Never-published work is split into small stacked PRs. One concern each. A move is its own PR.
- A cut-off builder or fixer is resumed with `spawn_continue`.
- A throttled reviewer is re-run on Opus 5.5 at once. Both reviewers still PASS on the same final commit. Each report names the model.
- `resource_status` before a spawn wave. Cap running agents. One at a time when memory is tight.
- If an agent fails twice, relaunch that task on Opus 5.5 or Grok 4.7, then the other. A CHANGES verdict is not a failure.
- Two main reviewers run the full checklist. A stack does not weaken the publish gate.

It writes the package checklist itself. Every line is a Flag-when check that traces to a real comment. Do not replace those lines with a pointer. Group them under these headings:

- Correctness
- Design: SSOT
- Design: environments and regions
- Alarms
- Design: API docs
- Tests
- Security
- Nits
- Description and commit
- Process checks
- Bot triage
- Design-doc link
- Reviewer habits

Bot triage says which bot output is real and which noise repeats. Classify the noise once. Do not turn that noise into a flag line.

Reviewer habits say what each alias tends to ask. Fold nothing into a vague "people ask". Keep the alias.

A design doc is a link. Tell reviewers to read it (your docs tool for a doc stored there). Do not paste the doc.

Standing checks (no new code comment, one source per value, enums, no bare private id, an odd case says when it happens, no look-alike names, no stub PR) live in warden-core and in the `warden` checklist. Point at them. Do not copy them, unless the mined comment adds a package detail. That detail is a new Flag-when line under the heading that owns it.

Description shape, the 200-word cap, commit text, and the PR title live in `for-warden`. Point at it. A package gap list may add missing items only.

Output shape: use the `warden` output, and add DESIGN and BOT TRIAGE lines when this package has a design doc or a bot table.

No absolute paths. No bare private ids in prose that is not itself the flag. A flag may quote the shape it catches.

## Gaps

- Principles the user supplies are mandatory. A clear miss blocks. If they are the same four, point at the checklist principle table. Do not restate them.
- A draft or a stale copy yields bot rules only. Re-mine after it is published.
- A force-push or re-upload can hide comments on earlier commits. Record that gap. Do not guess the words.
- Bot noise repeats. Put it in bot triage once.
- The same lessons often repeat: a fix on one function and not its twin; outside data compared as raw text; one literal in both code and tests; config keyed only by environment; model docs that omit direction, time zone, or sign. Those already have homes. Add a package line only when the comment has a detail the home does not.
