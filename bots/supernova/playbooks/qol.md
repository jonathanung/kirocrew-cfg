# QOL checklist (Supernova)

Five checks. `jobs/qol_metrics.py` measures them weekly into signals/qol.json;
the weekly report picks at most 3 fixes. A fix is small (one PR or one setting),
real (the number shows the problem) and checkable (the same number shows it worked).

| Check | Measure | Source | A problem when | Typical small fix |
|---|---|---|---|---|
| Q1 Build time | Median minutes of the last 15 CI runs vs the 15 before | `gh run list` (createdAt, updatedAt) | over 10 min, or up 20%+ | cache dependencies; split the slowest job; skip unchanged parts |
| Q2 Flaky tests | Commits whose CI both failed and passed; "flaky/retry/re-run" commits in 30 days | `gh run list` (headSha, conclusion); `git log` | 2+ in a week | quarantine the test with an issue; fix its timing or order dependence |
| Q3 Repeat review comments | The same opening words in 3+ review comments | `gh api repos/{owner}/{repo}/pulls/comments` | any repeat | a lint rule, a test, a template, or one line in CONTRIBUTING |
| Q4 Setup steps | Numbered steps and shell lines under the README's setup heading | README.md / CONTRIBUTING.md | over 8 steps, or no setup heading | one script that does the steps; a check that prints what is missing |
| Q5 Slow reviews | Median hours from PR open to first review, last 30 merged | `gh pr list --state merged` (reviews) | over 24 h | CODEOWNERS; smaller PRs; a daily review slot |

Also from chats (the bot, weekly): the same correction from the user twice, the
same question asked twice, a worker that retried the same step 3+ times. Each is
a QOL idea with the chat quote as proof.

## Writing the idea
`qol` row: `{check: "Q1", measure: "build 14 min, was 11", fix: "cache the dependency step", status: "open"}`.
One fix per row. Mark `done` only after the next weekly number shows the change.
