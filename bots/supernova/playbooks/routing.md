# Routing (Supernova)

Send each task to the best owner. Look owners up at run time: names change,
and the user's set of bots and skills is not known in advance.

## How to look up
1. Bots: `select_crew` for the roster, `route_crew` with the task's words for a ranked match.
   Hand work to a bot with `spawn_run(crew=<name>)`, never `agent=`.
2. Skills: `skill_search` with the words in the "search for" column. Read a skill before using it.
   Use a skill only when it needs no company-internal tool.
3. Pick the first match that fits. Record the pick in the in_flight row (`owner`).

| Task type | Search for (skill_search / route_crew) | If nothing fits |
|---|---|---|
| Fix a bug | "diagnose", "debug", "tdd" | a worker, with the bug's repro as its acceptance |
| Review a change | "review", "code review" | a worker that reads the diff with RULES.md and lists findings |
| Write a PR description | "pr description", "commit message", "technical writing" | the worker writes: what, why, how tested |
| Write or fix tests | "tdd", "writing tests", "test" | a worker; acceptance is the new test failing before the fix |
| Plan a feature | "plan", "spec", "design" | the bot writes a one-page plan in project/plans/ |
| Docs | "docs", "technical writing", "readme" | a worker edits the doc in a draft PR |
| Research a question | "research" | a worker reads public sources and writes project/research/<topic>.md |
| Triage issues | "triage", "issue" | the bot scores them with playbooks/action-items.md |
| Release or deploy | none | never: name it on Needs you for the user |
| Anything another bot owns | route_crew | hand it to that bot; do not repeat its job |

## Fallback
No bot and no skill fits: the bot does it with one worker, item-sized, and says
in the report that no specialist was found. Two misses for the same task type
become a QOL idea: "a skill for <task type> would save N runs a week".
