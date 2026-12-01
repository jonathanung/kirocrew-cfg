# Setup guide

This guide takes you from a fresh clone to working skills and bots. Each part
stands alone, so do only the parts you need.

1. [Before you start](#1-before-you-start)
2. [Install the warden review skills](#2-install-the-warden-review-skills)
3. [Use warden on a change](#3-use-warden-on-a-change)
4. [Add your own project's rules](#4-add-your-own-projects-rules-optional)
5. [Install a bot](#5-install-a-bot)
6. [Keep skills up to date](#6-keep-skills-up-to-date)
7. [Work on this repo](#7-work-on-this-repo)
8. [Troubleshooting](#8-troubleshooting)

## 1. Before you start

You need:

- **Kiro Crew**, installed and running. Skills and bots install into it.
- **Python 3.9 or later.** The tools use only the standard library, so you don't need `pip install`.
- **`git`**, and the **GitHub CLI `gh`** signed in (`gh auth status`). The warden loop and the
  Supernova bot use them.

Optional, only for the parts that use them:

| Tool | Needed for |
|---|---|
| Lean 4 via `elan` | the Formal Verifier bot (`bots/formal-verifier/playbooks/lean-setup.md`) |
| Node 22.18+, Bun or Deno | the `statechart` skill |

Clone the repo, then check that everything works:

```
git clone <this repo's URL> kirocrew-cfg
cd kirocrew-cfg
python3 tests/run_all.py
```

The tests write only to a scratch folder. They never touch your real `~/.kiro`.
A test that needs a tool you don't have prints `SKIPPED` and the reason.

## 2. Install the warden review skills

Warden is a code review loop. Sub-agents build a change, two reviewers from different
model families check it against one checklist, and nothing is published until both
say PASS and you OK it.

Preview first. This writes nothing:

```
python3 tools/skills.py install --all --dry-run
```

Then install:

```
python3 tools/skills.py install --all
```

This copies the 8 warden skills and the helper skills they use into
`~/.kiro/crew/skills/<name>/`. It skips any skill you already have, so it never
overwrites your edits. Open a **new chat** afterwards, because a chat lists its skills
when it starts.

Check what's installed at any time:

```
python3 tools/skills.py status
```

### What each warden skill does

| Skill | Use it to |
|---|---|
| `warden-core` | Hold the shared rules: the review loop, the gotchas, and the publish gate. Every other warden skill reads it first. |
| `warden` | Run one change: build in a worktree, run the precheck, run two reviewers, create draft PRs. It also holds the full review checklist. |
| `warden-dev` | Guide the builder agent, step by step, so the review finds nothing. |
| `warden-orchestrator` | Run many warden loops at once, for a stack of PRs. |
| `for-warden` | Write the PR description: four fixed sections, 200 words or fewer, plain English. |
| `create-warden` | Turn past review comments into a checklist for your own project. |
| `warden-evals` | Score a checklist edit against your own past PRs before you keep it. |
| `warden-formal-verification` | Review a PR whose fix is backed by a formal proof. |

`skills/DEPENDENCIES.md` lists the helper skills each one uses, and what still works
if a helper is missing.

## 3. Use warden on a change

In a Kiro Crew chat opened in your repo, say what you want built and add
"let warden handle it", or ask it to "review until PASS". The `warden` skill then:

1. Splits the work into small PRs, one concern each.
2. Gives each builder its own git worktree, and the builder commits only locally.
3. Runs `precheck.sh`, a fast script that catches new code comments, bare private ids and
   description problems.
4. Runs a cheap nit pass, then two main reviewers on two model families.
5. Sends one fix list back to the builder, and repeats until both reviewers say PASS.
6. Asks you before it creates any PR. PRs stay drafts until you read them and say publish.

Warden never pushes, posts review comments or publishes on its own.

You can run the two checks yourself:

```
bash ~/.kiro/crew/skills/for-warden/scripts/check-description.sh DESCRIPTION.md
bash ~/.kiro/crew/skills/warden/scripts/precheck.sh <base-commit> DESCRIPTION.md
```

## 4. Add your own project's rules (optional)

The `warden` checklist is generic. To add rules that only your project needs:

1. Install the template: `python3 tools/skills.py install warden-example`.
2. Copy `~/.kiro/crew/skills/warden-example/` to `~/.kiro/crew/skills/warden-<your-package>/`,
   and change `name:` in its `SKILL.md` to match the folder.
3. Ask Kiro Crew to "create a warden skill from my past PRs". `create-warden` reads your PR
   comments and writes one "Flag when" line for each repeated ask.
4. Optional: add eval cases under `~/.kiro/crew/skills/warden-evals/cases/`. The format is in
   `warden-evals/SKILL.md`. Then `warden-evals` can score each checklist edit.

> **Keep project material private.** Mined evidence, eval cases, reviewer quotes, commit ids
> and internal names stay in your own install. Don't commit them to this repo or to any shared
> repo. If you want a guard, copy `denylist.example.json` to `denylist.local.json` (git-ignored)
> and list your private terms. The pack check and the tests then refuse any file that contains them.

## 5. Install a bot

Each bot is one `.kirobot` file: a zip with its notes, worker rules, dashboard, check-ins
and jobs.

| Bot | What it does |
|---|---|
| Supernova | Go-to bot for one project. Uses only the repo, `git` and `gh`. |
| Dr. Ghostbot | Builds bots, jobs and skills, and checks their health. |
| The Skill Foundry | Improves your skills from review comments and chat corrections. |
| Formal Verifier | Writes Lean 4 proofs for your riskiest code, with a planted-bug check. |

1. Build the bundles. Each one lands in `dist/<key>.kirobot`:

   ```
   python3 tools/pack.py --check --all   # validate and scan for secrets; writes nothing
   python3 tools/pack.py --all
   ```

2. Install the installer skill: `python3 tools/skills.py install kirobot`.
3. Open a new Kiro Crew chat, give it the `.kirobot` file, and say "install this bot".
4. Accept or skip each card. The steps are: create, description, kit and notes, check-ins,
   capabilities, skills, and then each job. Nothing is created or scheduled without your OK.
5. Follow the last instruction the installer gives you. You send one line in the new bot's
   own chat so that it saves its notes and starts its setup.

The file format is in [FORMAT.md](FORMAT.md).

## 6. Keep skills up to date

After you `git pull` this repo:

```
python3 tools/skills.py status                    # new / same / package newer / changed locally
python3 tools/skills.py update --all --dry-run    # see what would change
python3 tools/skills.py update --all              # back up, then replace
```

- `update` backs up every skill it replaces, under `~/.kiro/crew/skill-backups/<name>/`.
- To undo, run `python3 tools/skills.py rollback <name>`.
- `update` refuses a skill you changed locally, and it shows you the diff. To keep your
  edit, bring it into the repo with `python3 tools/skills.py pull <name>`.
- Skills that Kiro Crew manages are refused unless you pass `--force-managed`.

## 7. Work on this repo

| Task | Command |
|---|---|
| Run every test | `python3 tests/run_all.py` |
| Validate and scan bundles | `python3 tools/pack.py --check --all` |
| Take your live skill edits back into `skills/` | `python3 tools/skills.py pull [names]` |
| Refresh all of `skills/` from your install | `python3 tools/snapshot.py` (`--check` only compares) |
| Compare copied skills with their upstream sources | `python3 tools/check_upstream.py` (needs network) |

After any edit to a file under `skills/`, regenerate `skills/manifest.json`, `VERSIONS.md`
and `skills/DEPENDENCIES.md` with `pull` or `snapshot`. The tests fail until those files
match.

A new bot goes in `bots/<key>/`, with a `kirobot.json` that lists every file. Read
[FORMAT.md](FORMAT.md) first.

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| A new skill doesn't show up in Kiro Crew | Open a new chat. A chat lists its skills when it starts. |
| `REFUSED ...: managed` | Kiro Crew owns that skill. Leave it, or pass `--force-managed`. |
| `REFUSED ...: installed copy changed locally` | Run `skills.py pull <name>` to keep your edit, or delete the installed copy and install again. |
| `snapshot.py` says `MISSING source` | That skill isn't installed. Run `skills.py install --all` first. |
| The pack check refuses a bundle | Read the reason. It found a credential, a home path, an email, a name, or a denylist term. Remove it from the bot's files. |
| A test says `SKIPPED` | A tool such as `kirocrew`, `lake` or Node is missing. Everything else still ran. |
