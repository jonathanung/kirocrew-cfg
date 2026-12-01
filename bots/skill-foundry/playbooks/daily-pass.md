# The Skill Foundry: daily pass and apply flow

The daily pass runs in the Daily Goal Reminder check-in (09:00), in the bot's own
chat. One optional script job, `chat-digest` (08:30), pre-digests chats so the
check-in reads one small file. No second agent job: it would repeat the check-in.

## Where state lives (W = the bot's workspace)

| Path | Written by | Holds |
|---|---|---|
| `W/state/last_seen.json` | check-in | `{"reviews": {"<id>": {"touched": "<time>", "seen": ["<comment id>"]}}, "last_run": "<iso>"}` |
| `W/state/chat_digest_state.json` | chat-digest | `{"last_ts": "<iso of newest human row read>"}` |
| `W/signals/chats-latest.json` | chat-digest | `{generated_at, since, count, items: [{session, title, ts, quote, after_assistant}]}` |
| `W/proposals/<id>.patch` + `<id>.md` | check-in | the exact diff and its evidence |
| `W/backups/<skill>/<UTC yyyymmddThhmmssZ>/<file>` | on approval | a copy of every file the patch touches, made before the edit |
| `W/changelog.jsonl` | on approval | `{date, skill, id, summary, backup}`, one line per applied change |

## The daily pass
1. Read `W/state/last_seen.json` and `W/signals/chats-latest.json`.
2. Reviews: only when the user granted a read tool for their code host (for example the public
   gh CLI, or a review server in MCP Servers). Keep reviews touched since `last_run`; read their
   comments; drop ids already in `seen`, the user's own comments and known bot noise.
   No tool: skip this step and say so once on the dashboard.
3. Chats: use `chats-latest.json`. If the job is not installed, fall back to `list_sessions` +
   `search_chat_history` (all_workspaces=true) with cues: "make sure", "not what I said", "only", "again".
4. Quiet exit: nothing new means record the key result, update `last_run`, one dashboard line, nothing_to_do.
5. Match each signal to a watched skill (below). Read the skill. Skip a fix that is already a rule,
   or already in the dashboard `proposed` list, or declined in the last 30 days.
6. Draft at most 5 a day: edit a copy, make the unified diff, check it applies, save
   `W/proposals/<id>.*`, add a `proposed` row with status `pending`.
7. Update `seen`, `last_run` and the dashboard in the same turn. Send nothing else.

## When the user OKs a proposal
1. Re-check the diff applies to the live file. If not, re-draft; never force it.
2. Back up each touched file to `W/backups/<skill>/<stamp>/`.
3. Apply the diff. Re-read the file and confirm the new lines are there.
4. Move the row from `proposed` to `recent_changes`; add a line to the skill's changelog and `W/changelog.jsonl`.
5. Undo = copy the backup back.
Declined: status `declined`, kept 30 days so it is not proposed again.

## Skills I watch
User-made skills only. A skill is built in when ANY of these holds; never touch those:
- its folder has `.builtin-skill-provenance` (synced by Kiro Crew) or `.kirocrew-managed` (a Kiro Crew app);
- its name is in a managed-skills manifest (a JSON file next to the skills that lists the names a
  package manager owns);
- it lives under a package manager's install folder.
Check the folder that holds the `SKILL.md` (a group folder has none of its own).

## Approvals the unattended pass needs (propose to the user; never change them yourself)
At 09:00 nobody is there to answer a prompt. Reading skills, state and the digest needs `fs_read`;
writing state, proposals and backups needs `fs_write` limited to `W/**`. Writes to a skill still
prompt, which is the second fence. A skill editor never needs the job-removal tools
(`cron_remove`, `cron_remove_all`, `cron_pause`): suggest removing them from its auto-approvals.
