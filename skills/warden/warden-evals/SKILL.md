---
name: warden-evals
description: After an edit to a warden skill, re-review past PR diffs and score how many human comments the new text catches. Cases are your own and stay local.
---

# warden-evals

## When to use
Use this after any edit to a warden skill, or to test a lessons-loop proposal.
Run it before you keep the edit.
It tells you whether the edit catches more of the old human comments.

A score never changes a skill.
The score is input to a proposed change.
That change waits for the user's OK.

## Cases
Each file in `cases/` (next to this file in your install) is one published revision of a past PR.
This package ships no cases. Cases quote private reviews, so keep them on your machine. Never commit them to a shared repo.

Write one file per revision, named `NN-short-topic.md`:

```
# <short topic>

- PR: <PR id or link> revision <n>
- Package: <package>
- Revision: <n>
- Diff: <the command that prints the diff, e.g. git diff <base>..<tip>>

## Comments

### 1
- Who: reviewer
- File: <path or (none)>
- Line: <line or (none)>
- Category: <testing, correctness, process, ...>
- Score: yes | no
- Text: <what the reviewer asked>
```

A comment counts (`Score: yes`) when a reviewer asked for something.
Do not count a bot, the author's reply, or a bare agreement that adds no ask.

## Rerun
1. Read the warden skill you changed. Do not open the comment list until you score.
2. Get the diff the way the case says. Read the description from that same revision.
3. Run one reviewer the way that skill tells you to review.
   The reviewer reads only that skill, the diff, and the description.
   The reviewer does not post, reply, or publish.
4. The reviewer writes findings in that skill's review format.

## Score
A comment is caught when one finding is the same ask on the same code.
Other words are fine.
Per case: caught divided by the count of `Score: yes` rows.
Overall: add the cases, then divide.

## Record
Append one row per case to `results.tsv` in your install.
Columns, in order: date, skill, skill change, case, caught, total.
Date is UTC, `YYYY-MM-DD`.
Skill is the skill you edited.
Skill change is one short line about the edit.
Case is the case file name, without `.md`.
Caught and total are whole numbers.
If the file is missing, write the header row first.
Do not delete old rows.
