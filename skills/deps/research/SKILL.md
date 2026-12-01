---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

Spin up a **background agent** to do the research, so you keep working while it reads. Start it with a fresh context window.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it where the repo already keeps such notes; match the existing convention, and if there is none, put it somewhere sensible and say where.

## Kiro Crew notes

Adapted for Kiro Crew from mattpocock/skills@4ae2317 (MIT).

- Kiro Crew tool names are qualified: `mcp_kirocrew_core_<tool>` (for example `mcp_kirocrew_core_spawn_run`). Load a deferred tool with tool_search first.
- Put scratch files under `$KIROCREW_SCRATCH`, not `/tmp`.
- Project rules live in `.kiro/steering/*.md`, the package `README.md`, and design docs in your docs tool. Read them where this skill says GLOSSARY.md, ADRs or AGENTS.md.

- **Background agent:** start it with `spawn_run` (one task), then end your turn. Its result comes back as a completion event.
- **Primary sources at your company:** official docs (your internal docs site, documentation MCPs), the dependency's source checkout, code search, design docs in your docs tool, and your internal wiki. Use `web_search` / `web_fetch` for public sources and cite each link.
- No repo convention for notes: save under `$KIROCREW_SCRATCH` and tell the user the path, or ask before writing into a package.
