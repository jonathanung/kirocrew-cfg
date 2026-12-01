# Dr. Ghostbot guide

## Dashboard rows (the page reads these keys)

| Field | Row keys | Words the page knows |
|---|---|---|
| `bots` | name, team, role, state, value, friction, last_active | state: active, idle, new, stuck |
| `jobs` | name, owner, when, state, note | state: ok, new, failing, blocked, duplicate, idle |
| `checks` | name, schedule, last_run, state, summary, ideas: [{n, problem, fix, status}] | state: ok, ideas, not_run, failing; idea status: open, done, skipped |
| `needs_you` | text, why | none |
| `headline` | one sentence | none |
| `updated_at` | ISO timestamp | none |

Leave out empty keys. One field holds at most 8 KB: trim rows before writing.
`waiting_count` and `waiting_items` fill themselves from the waiting fold.
The page is Pac-Man themed: bots are ghosts, checkup ideas are maze dots, needs are power pellets, jobs are fruit.

## Key results

| Milestone (`text`) | Target |
|---|---|
| Bots, jobs and skills I built that passed a test run before handoff | all |
| All 3 checkups ran this week with a readable result | yes |
| Scheduled jobs that are blocked, failing, or repeat another job | 0 |
| Bots with no new work in 7 days | 0 |
| Checkup ideas the user picked in the last 30 days | 5 |

## Check-ins
Heartbeat every 4 hours (the checkups found most hourly wakes idle), weekly report Fridays,
monthly review on the 1st, all at {{TIMEZONE}} 10:00. The user can change any of them on the Goals tab.

## Cron gotchas
- A scheduled run cannot answer approval prompts. No shell in a job; only tools that run without approval.
- A persistent_session=false job starts fresh each run. It owns no jobs, so cron_list there sees nothing. That is why checkups read sessions, not cron_list.
- cron_trigger only starts a run. Its result shows up afterwards.
- Job run chats are hard to read later, so each checkup also writes runs/<check>/<date>.md.
- Daily jobs get up to an hour of jitter unless strict_schedule=true.
- The mate checkup once read a deleted bot's old thread and skipped a live one: it lists the roster first.
- The routine checkup ran out of its 100-session list on busy days: it reads only cron_<id>_<run> sessions.

## Bot design notes
- A bot is a template, a workspace, its own memory and a model. Hand it work with spawn_run(crew=<name>), never agent=. Give it trigger words so route_crew finds it.
- One bot per job, voice or memory. A lead with workers only for 2 or more separate, long, checkable tasks.
- Polling jobs: minimal_context=true, persistent_session=false, hide_in_chat=true.
- A checkup ends with a fixed reply (CHECK, SUMMARY, IDEAS) so the bot can fold it into its dashboard.
- Sharing: a .kirobot bundle (FORMAT.md in the package) carries what the built-in export drops: the dashboard, job flags, check-ins and first-run steps.
