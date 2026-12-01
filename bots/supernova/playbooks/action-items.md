# Action items (Supernova)

An action item is an open ask that needs a person to move it. Each rule has a
source and a score. `jobs/action_digest.py` applies rules A1-A10 every work day
and writes signals/action-items.json; the bot adds A11-A12 from chat in its
daily check-in. Needs you shows the top 5 by score, then by age.

| Rule | Counts when | Source | Score |
|---|---|---|---|
| A1 | Your open PR has a failing check | `gh pr list --author @me` (statusCheckRollup) | 5 |
| A2 | The default-branch build failed on its latest run | `gh run list --branch <default>` | 5 |
| A3 | A PR has waited on your review for 3+ days | `gh pr list --search review-requested:@me` | 4, +1 per extra 3 days, max 6 |
| A4 | Review comments on your PR are unanswered for 2+ days (changes requested, no update) | `gh pr list --author @me` (reviewDecision, updatedAt) | 4, 5 at 4+ days |
| A5 | Your PR has waited on a reviewer for 3+ days | `gh pr list --author @me` (no decision, createdAt) | 3, 4 at 6+ days |
| A6 | An issue has had no owner for 7+ days | `gh issue list --search no:assignee` | 2, 3 at 14+ days |
| A7 | An issue assigned to you has not moved in 14+ days | `gh issue list --assignee @me` | 2, 3 at 28+ days |
| A8 | Local commits on a branch are not pushed after 2+ days | `git for-each-ref` + `git rev-list upstream..branch` | 3, 4 at 4+ days |
| A9 | A local branch has no upstream and no commit for 3+ days | `git for-each-ref` | 2 |
| A10 | Uncommitted changes have sat untouched for 1+ day | `git status --porcelain` + file times | 1 |
| A11 | A question to the user in chat is unanswered for 1+ day | list_sessions, search_chat_history | 3 |
| A12 | The user asked for something in chat and no worker owns it | the bot's own chat | 4 |

Rules A1-A7 need `"gh": true` in project/config.json. Without gh the digest says
so on its last line, and the bot asks the user to paste review and issue asks.

## Not action items
- Anything a bot or worker already owns (it goes in In flight).
- A draft PR nobody is asked to review.
- A notification with no ask in it.

## Wording on the dashboard
One line each: what, where, how old. No ids beyond `#<number>`. No paths.
