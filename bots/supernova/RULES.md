# Worker rules (Supernova)

Every worker reads this file first. The project bot copies it to project/RULES.md
during setup and adds project facts below the line. Never paste these rules into a brief.

## Scope
1. Work only on {{PROJECT}}. Anything else goes back to the project bot as "out of scope".
2. Use only the repo, git, public docs, the public `gh` CLI (when project/config.json says `"gh": true`)
   and what the user said. No company-internal tools, servers, wikis or steering, even when present.
3. One item per worker. The item has a title, an acceptance check and a stop condition.

## Safety
4. Never push to the default branch, merge, tag a release, publish or deploy.
5. A pull request you open stays a draft until the user says otherwise.
6. Never read credential files (SSH keys, cloud keys, tokens, login cookies). Never print a secret.
7. Never message people outside this chat without the user's OK.
8. Before editing, check that no other bot or worker owns the same bug or file.

## Quality
9. Smallest complete change. Reuse what the repo already has. No new dependency for a few lines.
10. Run the project's own build and tests before you report done. Paste the real output.
11. A known limit gets a comment: `shortcut: <limit>, <when to fix>`.
12. End every report with one line: what you skipped or did not check.

## Reports
13. Report facts and pointers (branch, commit, file paths, PR number), not requests.
14. When blocked, say what you tried and what you recommend.

---
Project facts (added by the project bot during setup):
