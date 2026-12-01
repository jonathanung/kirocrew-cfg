# KiroCrewBots

> Work in progress.

Two things for Kiro Crew users:

- **Shareable bots.** Each bot in `bots/` packs into one `.kirobot` file: its notes, worker
  rules, dashboard, check-ins and scheduled jobs. Another user installs it with the `kirobot`
  skill, one confirmation card at a time.
- **Warden, a code review loop.** These skills build a change with sub-agents, review it with
  two reviewers from different model families, and keep each PR a draft until both pass and
  you OK it.

**New here? Start with [SETUP.md](SETUP.md).** It covers install, first use, adding your own
project's rules, bots, updates and troubleshooting.

## Bots

| Bot | Key | What it does | Jobs |
|---|---|---|---|
| Supernova | `supernova` | go-to bot for one project: repo, git and the public `gh` CLI only | 4 scripts: action digest, review flow, QOL numbers, stale issues |
| Dr. Ghostbot | `dr-ghostbot` | builds bots, jobs and skills, and checks their health | 3 agent checkups |
| The Skill Foundry | `skill-foundry` | keeps your own skills sharp from review comments and chat corrections | 1 script: chat digest |
| Formal Verifier | `formal-verifier` | Lean 4 proofs for your riskiest code, with a planted-bug check | 1 script: hourly round gate |

## Requirements

- Kiro Crew, to install and run the bots.
- Python 3.9 or later, for the tools and tests. No third-party packages.
- Optional: `git` and the GitHub CLI `gh` (Supernova jobs), Lean 4 via `elan`
  (Formal Verifier; see `bots/formal-verifier/playbooks/lean-setup.md`), and
  Node 22.18 or later, Bun or Deno (the `statechart` skill).

## Layout

```
SETUP.md  FORMAT.md  VERSIONS.md  LICENSE  THIRD_PARTY_NOTICES.md  denylist.example.json
LICENSES/          full texts of the MIT licenses for the copied skills
bots/<key>/        one folder per bot (kirobot.json, briefing.md, RULES.md, parts)
common/            parts shared by bundles, one copy, copied in at pack time
skills/kirobot/    the install skill (SKILL.md + install.py)
skills/warden/     the warden code review skills (generic, any repo)
skills/project/    project overlay template (install by name only)
skills/deps/       the skills they use (skills/DEPENDENCIES.md says which needs which)
skills/manifest.json  version, sha256 and needs of every skill above
tools/pack.py      check and build bundles
tools/skills.py    install, update, roll back and pull skills
tools/snapshot.py  refresh skills/ from an install, and regenerate the manifest
tools/check_upstream.py  compare the copied skills with their upstream commits
tests/run_all.py   every test, one command
dist/              built bundles (not in git)
```

## Warden skills

| Skill | Use it to |
|---|---|
| `warden-core` | Hold the shared loop, gotchas and publish gate (read first) |
| `warden` | Run one change: worktree, precheck, two reviewers, draft PRs. Holds the full checklist |
| `warden-dev` | Guide the builder so the review finds nothing |
| `warden-orchestrator` | Run many loops at once for a stack of PRs |
| `for-warden` | Write the PR description: four sections, 200 words or fewer |
| `create-warden` | Mine your past review comments into a project checklist |
| `warden-evals` | Score a checklist edit against your own past PRs (cases stay local) |
| `warden-formal-verification` | Review a PR whose fix is backed by a formal proof |

## Pack a bot

```
python3 tools/pack.py --check --all   # validate and scan; writes nothing
python3 tools/pack.py --all           # dist/<key>.kirobot
```

The check refuses a bundle that holds credentials, credential paths, chat or
memory files, absolute home paths, email addresses or personal names. To also
refuse your own private terms (company names, internal hosts, project names),
copy `denylist.example.json` to `denylist.local.json` (git-ignored) and fill it in.

## Install a bot

Give the installing bot the `kirobot` skill (`python3 tools/skills.py install kirobot`)
and the `.kirobot` file, then say "install this bot". The skill runs
`install.py plan --dry-run`, then raises one card at a time: create, description,
kit and notes, check-ins, capabilities, skills, and each job. Nothing is created
or scheduled without your OK.

## Skills

```
python3 tools/skills.py status                     # new / same / package newer / changed locally
python3 tools/skills.py install --all --dry-run    # what it would copy
python3 tools/skills.py install --all              # copy only the missing ones
python3 tools/skills.py update warden --dry-run
python3 tools/skills.py rollback warden
python3 tools/skills.py pull                       # take your live edits back into the package
```

Skills go to `~/.kiro/crew/skills/<name>`. `install --all` copies the generic
`warden` review skills and their dependencies. `skills/project/warden-example` is a
template for adding your own project's rules on top of the warden checklist; it
installs only when you name it. `warden-evals` scores checklist edits against your
own past PRs: its cases quote private reviews, so they stay in your install and are
never shipped here.

## Test

```
python3 tests/run_all.py
```

It writes only to a scratch folder (`$KIROCREW_SCRATCH`, else a temp dir).
`skills.py` runs against a fake home there, and `kirocrew cron preview` runs
against a throwaway `KIROCREW_HOME`. Tests that need a tool this machine lacks
(`kirocrew`, `lake`, a TypeScript runtime) say SKIPPED and why.

## License

Apache License 2.0. See [LICENSE](LICENSE). 23 skills under `skills/deps/` are
copied or adapted from MIT-licensed projects (pstack in cursor/plugins, and
mattpocock/skills). [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists each
one with its source commit and the full MIT text; `LICENSES/` holds the same texts.

To check the copies against their sources (needs network):

```
python3 tools/check_upstream.py
```
