# The .kirobot format, version 1

A `.kirobot` file shares one Kiro Crew bot: who it is, its notes, its worker
rules, its dashboard, its check-ins and its jobs. Kiro Crew has no built-in way
to share a bot with all of these, so this is a plain zip plus an install skill
(`skills/kirobot/`) that raises ordinary cards. Nothing in a bundle runs or is
created until the user OKs it.

## Layout

A zip of ONE folder, named after the bot's key:

```
<key>/
  kirobot.json          the manifest (below)
  briefing.md           setup steps and short rules; becomes the bot's notes (4000 characters max)
  RULES.md              rules every worker reads first
  dashboard/model.json  the dashboard fields (optional, with view.html)
  dashboard/view.html   the dashboard page; reads every model field, nothing else
  jobs/*.py | jobs/*.md script jobs (sync `run(ctx)`) and agent-job prompts
  ...                   any other text parts the bot reads: playbooks/, templates/, examples/, tools/
  skills/<name>/        skills the bundle ships, copied from the package's skills/
```

Text files only (UTF-8, no NUL bytes). No symlinks, no absolute or `..` paths.
At most 20 MB unpacked.

## kirobot.json

| Key | Type | Rule |
|---|---|---|
| `format` | `"kirobot"` | required |
| `format_version` | `1` | required |
| `key` | string | the folder name, `[a-z0-9-]`, 40 max |
| `version` | string | the bundle's own version, 20 max |
| `name` | string | 1-24 characters (the `crewmate.create` limit) |
| `goal` | string | 1-200 characters (the `crewmate.create` limit) |
| `description` | string | 1-1000 characters |
| `triggers` | list of strings | suggested trigger words; the user adds them in the Bot editor |
| `model` | string | optional; `""` keeps the default |
| `check_ins` | object | `daily`, `weekly`, `monthly`, `heartbeat` (true/false), `interval` (30, 60, 120 or 240 minutes), `time` (`HH:MM`, shared), `weekday` (0 = Sunday .. 6), `month_day` (1-28) |
| `capabilities` | object | `needs_servers` (MCP servers it needs), `deny_servers` (servers it must not use; `@company-internal` means every company-internal one), `auto_approve_reads` (read tools to run without asking) |
| `placeholders` | list | which placeholders the bundle uses (below) |
| `common` | object | bundle path -> path under `common/`, copied in at pack time |
| `skills` | list | `warden/<name>`, `project/<name>`, `deps/<name>`, `<name>`, or a glob such as `deps/*`; a glob never pulls in a project-specific or managed skill (`skills/manifest.json`) |
| `skill_needs` | list of strings | skills the shipped ones name but the bundle does not carry |
| `jobs` | list | below |
| `files` | list | every bundle path except `kirobot.json` and `skills/`; pack refuses a missing or an unlisted file |
| `packed` | object | written by pack: `sha256` per file; install refuses a mismatch |

### jobs[]

| Key | Meaning (maps to `cron_add`) |
|---|---|
| `name` | `[a-z0-9-]`, unique; installed as `<key>-<name>` |
| `kind` | `script` (no model; `file` is a `.py` with a sync `function`) or `agent` (`file` is the prompt `.md`) |
| `file`, `function` | the job file; `function` defaults to `run` |
| `cron_expr` | 5 fields; minute is one number; hours inside 7-19; one run a day unless `hourly: true` |
| `timezone` | usually `{{TIMEZONE}}` |
| `message` | script jobs: the `ctx.message` text (JSON options); agent jobs take the prompt file instead |
| `timeout`, `timeout_secs` | script subprocess limit (0-3600 s); whole-run budget (seconds) |
| `minimal_context`, `persistent_session`, `hide_in_chat`, `silent`, `strict_schedule` | as `cron_add` |
| `member_bound` | pass the new bot as `member_id`. A bound script job may not message a session, so a job that hands work to the bot's chat sets `false` |
| `about` | one line shown when the job is offered |

## Placeholders

| Placeholder | Filled by | With |
|---|---|---|
| `{{TIMEZONE}}` | install (`--set`) | the user's IANA zone |
| `{{USER}}` | install (`--set`), or left for the bot | what the bot calls the user |
| `{{PROJECT}}` | the bot, during its setup | the project's name |
| `{{WORKSPACE}}` | install, after the bot exists | the new bot's workspace folder |
| `{{SLOT}}` | install, after the bot exists | the new bot's chat slot (`install.py where`) |
| `{{BOT}}` | install | the new bot's key |

Any other `{{X}}` is refused by pack.

## Script jobs

`file.py:function`, sync only. Read `ctx.message`; deliver with `ctx.notify()`;
end with `raise Skip()` (quiet), `Report(msg)` (deliver, keep the job) or
`Done(msg)` (deliver, remove the job). Each job treats `dry=1` as "show what you
would do, write nothing". Shared helpers live once in `common/jobs/kbjob.py`;
pack pastes them where a job says `from kbjob import *  # kirobot:inline`, so
every installed job is one file. Script jobs run in a sandbox that hides cloud
and SSO credential folders, so a job that needs a company login is an agent job.

## What pack refuses (`tools/pack.py --check`)

- a manifest value out of range, an unknown key, a bad cron line, an async or missing job function;
- a listed file that is missing, or a present file that is not listed;
- a `briefing.md` over 4000 characters;
- a dashboard field the page reads that the model lacks, or the reverse;
- credentials (cloud keys, tokens, private keys, cookie headers, JWTs), credential paths, memory or chat files,
  chat transcript rows, absolute home paths, email addresses (reserved example domains are allowed);
- personal names read from this machine at run time (login, account name, git `user.name`, `$KIROBOT_DENY_NAMES`);
- every entry of your local denylist (`denylist.local.json`, or the file `$KIROBOT_DENYLIST` names; the
  format is in `denylist.example.json`). Put company names, internal hosts and project names there, never in the repo.

The same checks run over every file in `skills/` (`--all`) and, in `tests/run_all.py`, over every tracked file.

## Versions

`format_version` changes only when an old installer could misread a new bundle.
New optional keys do not change it; installers ignore keys they do not know.
