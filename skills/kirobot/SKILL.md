---
name: kirobot
description: Install a bot from a .kirobot bundle, one card at a time, with the user's OK for every step. Use when the user gives you a .kirobot file or asks to install, import or set up a shared bot. Nothing is created, changed or scheduled without the user's OK.
triggers: kirobot, .kirobot, install a bot, import a bot, shared bot, bot bundle
---

# Install a .kirobot bundle

A `.kirobot` file is a zip of one bot folder: `kirobot.json` (name, goal,
description, check-ins, capabilities, jobs), `briefing.md` (the bot's notes),
`RULES.md` (worker rules) and its parts. Kiro Crew has no built-in way to share
a bot with its dashboard, jobs and check-ins, so this skill does it with
ordinary cards. `install.py` sits next to this file. Run it from this folder.

## Rules
- One step at a time, each on a dashboard turn the user sent. Raise the card, end the turn, wait.
- Nothing is created, changed or scheduled without the user's OK for that exact step.
- Never edit `~/.kiro/crew/config.json`, an agent file or another bot's memory by hand.
- A refused or expired card is a "no": skip that step, say so, go on to the next.
- Keep your place with `save_notes`: "kirobot <key>: step N done".

## Steps

1. **Plan.** `python3 install.py plan <file.kirobot> --dry-run` shows the steps and writes nothing.
   Show the user the bot's name, goal, jobs and skills in one short table. Ask: "Install it?"
   On yes: `python3 install.py plan <file.kirobot> --set TIMEZONE=<their IANA zone> [--set USER=<what to call them>]`.
   It checks every file's checksum, refuses unsafe paths, and unpacks to a staging folder.
   `REFUSED` means stop and show the reason.
2. **Create.** Raise `crewmate.create` with the plan's `name` and `goal` (`propose_change`).
   After the user presses it, find the new bot's key, workspace and chat slot:
   `python3 install.py where <bot key>`.
3. **Description.** Raise `crewmate.update` with `{"name": <key>, "fields": {"description": ...}}` from the plan.
4. **Kit and notes.** Ask: "Copy the bot's kit into its workspace?" On yes:
   `python3 install.py place <staging> --workspace <workspace>`. Only the new bot can write its own
   notes, so give the user this line to send in the new bot's chat:
   "First run: read kirobot/briefing.md and save it whole as your notes with save_notes, then start SETUP step 1."
5. **Check-ins.** Raise `crewmate.check_ins` with the plan's values and `"member": <key>`.
   Check-ins need a goal; if the card says so, raise it again after step 2's goal is saved.
6. **Capabilities.** Tell the user which servers the bot needs, which reads it should run without asking,
   and which servers it must never use (`@company-internal` means every company-internal server:
   name them together). The new bot asks for these itself in its chat with `request_capabilities`;
   the user presses each card.
7. **Skills.** For each skill the plan lists, ask once. On yes:
   `python3 install.py place <staging> --workspace <workspace> --skills <a,b|all>`. They go into the
   bot's own `skills/` folder, so only that bot sees them. It refuses to overwrite a different copy.
8. **Jobs.** Offer each job alone: name, schedule, what it does, script or model. On OK:
   `python3 install.py job <staging> <job> --workspace <workspace> [--member <key>] [--slot <slot>] --set TIMEZONE=<zone>`.
   For a script job this copies the script into the crons folder; run the printed
   `kirocrew cron preview ... -m 'dry=1'` and show its output. Then call `cron_add` with exactly the printed
   arguments. Pass `member_id` only when the plan's job is member-bound. A job the user declines is not made.
   `approval_mode` is never set to auto by you.
9. **Done.** One message: what was installed, what was skipped, the bot's first-run line from step 4.

## Placeholders
`{{TIMEZONE}}` (an IANA zone), `{{USER}}` (what the bot calls the user), `{{PROJECT}}` (the bot
fills it during its setup), `{{WORKSPACE}}` and `{{SLOT}}` (from `install.py where`), `{{BOT}}` (the key).
`install.py job` refuses while a job's arguments still hold one.

## Undo
- A job: `cron_remove` with its id, only on the user's OK; delete the copied script from the crons folder.
- The kit: delete `<workspace>/kirobot/` and the skills `place` copied.
- The bot: the user deletes it on the Bots page.
