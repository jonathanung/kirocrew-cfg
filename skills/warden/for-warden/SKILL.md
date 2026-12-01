---
name: for-warden
description: Write a PR (code review) description that passes the warden review. Short, human-readable, no repetition, ASD-STE100 Simplified Technical English, fixed four-section template. Use when asked to write, draft, rewrite or tighten a PR description, a code review description, or "a description for warden".
version: 1.11.0
tags:
- skill
- code-review
- pr
- pull-request
- writing
---

# PR description for a warden review

The goal: a description that is concise and human readable.
Every rule below serves that goal.

**Human readability comes first.** The description does not need to cover
everything. It covers what the PR does, why, and only the technical details a
reviewer needs to judge it. Leave the rest to the code, comments and tests.

## 1. Collect facts first

Do not write until you have these facts. Read them; do not guess.

1. The diff: `git diff <base>...HEAD` (or `gh pr diff` / the PR page).
2. The commit messages: `git log <base>..HEAD --oneline`.
3. The reason (business need, issue, customer issue). If it is not in
   the commits, ticket, or conversation, ask the user. Do not invent a reason.
4. Rejected alternatives. Take them from the conversation or design notes.
   If none are known, ask the user once. If there were none, write `None.`
5. Test evidence: exact commands and their real output (pass/fail counts,
   coverage numbers). Run the tests if you can. Never invent output.

## 2. Template

Use these four headings, in this order. No other sections. No title echo,
no summary, no closing text, except two allowed last lines after the four sections:
`Depends on: #...` (stacked PRs only) and the AI-assisted note. They do not count
toward the 200-word budget.

~~~markdown
## What changed
- <one change per bullet, max 5 bullets>

## Why we are making this change
<1-3 sentences: the business reason and who it helps>

## Alternatives & Tradeoffs
- <alternative>: rejected because <reason>.

## How to test / Test results and coverage
<exact replication steps, numbered>

```
<exact command>
<trimmed real output: summary lines only>
```
Coverage: <number, or "Not measured">
~~~

### Section rules

| Section | Rule |
|---|---|
| What changed | Open with what the user or operator now gets, in plain words. Then what the code does now. Short and plain. Technical words only when no plain word is true (class, API and file names are OK). No "why" here. |
| Why | The business reason: user impact, risk, cost, ticket. No code details. Do not restate "What changed". |
| Alternatives & Tradeoffs | Each rejected option and the reason, one bullet each. State the cost of the chosen option if there is one. `None.` is valid. |
| How to test | Steps a reviewer can copy and run. Real command output, trimmed to the result lines. Include coverage numbers when you have them. For a UI change, attach before/after screenshots; if you cannot take them, say so and give the command that starts the page. Each screenshot marked Pass must show its claim in the image (the selected filter, the ids, the error text); a caption alone proves nothing. For each edge case, add one line: when a real user hits it. A mutation line names the change, the test that fails, and what that proves. |

## 3. No repetition

Each fact appears once, in the one section that owns it.

- "What" lives only in What changed.
- "Why" lives only in Why.
- Do not repeat the PR title in the body.
- Do not end with a summary of the sections.
- If two bullets say the same thing in different words, delete one.

### No names, no revision history

The description says what the code does now. It is not a reply to comments.

- Do not name reviewers or users. Not "answers reviewer-d's comment", not "per Warden".
- Do not tell revision history: no "in r1 ... now in r2", no "addresses review feedback".
- Answer each comment in a reply on that comment thread, not in the description.
- A reviewer asks why there were several revisions before review: reply on that thread, one line per revision. Keep the description to the four sections.
- A revert PR: link the reverted PR, the symptom and the cause, one line each. Put the full failure chain in the ticket and link it.

### No ghost references

A reader with no team context must understand every line.

- Do not cite private ids or labels: no "A27", "Defect 4", "Design 3.6", "item 5", "the YAGNI round".
- Say what the change does instead. "Staging opens the staging site" beats "Fixes Defect 4".
- Issue or PR ids are OK only as a full link, and the text must make sense without opening it.

## 4. ASD-STE100 (Simplified Technical English)

Target: 95% or more of sentences follow these rules.

1. One instruction or one statement per sentence.
2. Descriptive sentences: 25 words or fewer. Procedural steps: 20 words or fewer.
3. Use the active voice. "The handler validates the input." Not "The input is validated."
4. Use simple tenses: present, simple past, simple future.
5. Use approved, simple words with one meaning. Prefer: use, make, show,
   start, stop, add, remove, change, fix, test, prevent.
   Avoid: leverage, utilize, facilitate, robust, seamless, ensure (use "make sure"),
   in order to (use "to"), very, basically, simply.
6. One word for one concept. Do not switch between synonyms.
7. Write steps as commands (imperative): "Run the tests." "Open the page."
8. Use articles (a, an, the). Do not drop them to shorten text.
9. Do not stack more than three nouns ("cache key generation logic" -> "the logic that makes cache keys").
10. No "-ing" forms as nouns or as sentence openers where a verb works.
11. Technical names (APIs, classes, flags, commands) are allowed as-is in backticks.

## 5. Length budget

- Whole description: 200 words or fewer, excluding code blocks, test output, one
  before/after table, and the two allowed last lines.
- What changed: max 5 bullets, each one line. You may add one short before/after
  table (labels and values, no sentences) when a change has several cases.
- Why: max 3 sentences.
- Count, do not guess. Run this on the draft before you return it:

  ```bash
  awk '/^```/{c=!c;next} !c && !/^\|/ && !/^(Depends on|AI-assisted)/' DESCRIPTION.md | wc -w
  ```

  Over 200: cut, then count again.
- Then run the full check. It fails on more than 200 words, extra headings,
  revision-history lines and bare ids. Fix every FAIL:

  ```bash
  bash ~/.kiro/crew/skills/for-warden/scripts/check-description.sh DESCRIPTION.md
  ```
- 200 words is a ceiling, not a target. Stop when the reader has what they need.

## 6. Self-check before you return it

Score the draft against this list. Fix every "no" before you return it.

| Check | Pass? |
|---|---|
| Exactly the four headings, in order | |
| No fact appears in two sections | |
| Title is not repeated in the body | |
| PR title starts with `[<package>]`, the exact repo or package name | |
| No reviewer or user names, no revision history | |
| A reviewer new to this code could explain the change after one read | |
| Only what, why and the important technical details; nothing a reviewer can skip | |
| No ghost references (A27, Defect 4); any id is a full link | |
| ≤200 words, counted with the command in section 5 | |
| UI change: before/after screenshots, or a note on how to take them | |
| Each Pass screenshot shows its claim in the image | |
| Each edge case says when a real user hits it | |
| Commit message: short subject, body ≤3 lines, shorter than and not a copy of the description | |
| Every sentence ≤25 words (steps ≤20) | |
| Active voice, simple tense | |
| No banned words from rule 4.5 | |
| Test output is real, not invented | |
| Reason came from a source, not a guess | |

STE compliance: count sentences that break any rule in section 4.
`compliant = 1 - (breaking / total)`. Must be ≥ 0.95. If it is lower, rewrite
the breaking sentences.

Return the description only. Then, on a separate line after it, give one line:
`STE: <n>/<total> sentences compliant (<pct>%) · <words> words`.

## 7. Example

~~~markdown
## What changed
- `OrderRetryHandler` now retries failed payments 3 times with backoff.
- Added the `payment.retry.max` config flag. Default is 3.

## Why we are making this change
Payment calls fail during short provider outages. Customers then see a
failed order. Retries recover most of these orders without customer action.

## Alternatives & Tradeoffs
- Queue failed payments for a later batch: rejected because the customer waits minutes.
- Retry in the client: rejected because each client needs its own fix.
- Tradeoff: a failed order now takes up to 7 seconds longer to fail.

## How to test / Test results and coverage
1. Run the unit tests.
2. Set `payment.retry.max=0` and confirm that the old behavior returns.

```
$ ./gradlew test
BUILD SUCCESSFUL
Tests: 142 passed, 0 failed
```
Coverage: `OrderRetryHandler` 96% line coverage (was 81%).
~~~

## 8. Commit message

The commit message and the PR description do different jobs. Do not copy one into the other.

- Subject: one line, 72 characters or fewer, an imperative verb ("Add", "Fix", "Move").
- Body: optional. At most 3 short lines on what this one commit does.
- Always shorter than the PR description. Never a copy of it, in whole or in part.
- No headings, tables, test output or alternatives. Those live in the PR description.
- If the body cannot be short and about one change, move the detail to the PR description, or leave it out.

## 9. Posting the PR

- **PR title:** always starts with the repo or package name in brackets:
  `[my-service] feat(links): Add receipt links`.
  Use the exact package name, never a broader project name. Two or more packages:
  `[first-package + 1 more]`. When you set the title with `gh pr edit --title`, keep the prefix.

This skill writes the text only. To create or update the PR itself, follow the
`code-reviews` skill and pass this text as the description.
