---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.

## Kiro Crew notes

Adapted for Kiro Crew from mattpocock/skills@4ae2317 (MIT).

- Kiro Crew tool names are qualified: `mcp_kirocrew_core_<tool>` (for example `mcp_kirocrew_core_spawn_run`). Load a deferred tool with tool_search first.
- Put scratch files under `$KIROCREW_SCRATCH`, not `/tmp`.
- Project rules live in `.kiro/steering/*.md`, the package `README.md`, and design docs in your docs tool. Read them where this skill says GLOSSARY.md, ADRs or AGENTS.md.

- **Sub-agents for facts:** dispatch with `spawn_run` (one batch, a short brief each). Do not poll; the results come back as completion events.
- **Asking a round:** in the dashboard, `ask_question` takes up to 4 questions per card with clickable options. Use it when a round has 4 or fewer questions; otherwise use the text format above.
- Record settled decisions somewhere durable (the work ledger, a file in the repo, or the session ledger) before the session ends.
