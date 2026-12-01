# Skill dependencies

Found by `tools/snapshot.py`. A reference counts when it is a backticked name of an installed
skill, a `skills/<name>/` path, or "load / use / read / run the X skill" wording. Plain English
words do not count. "Managed" means the installed folder holds `.kirocrew-managed` or `.builtin-skill-provenance`;
`tools/skills.py update` refuses those unless `--force-managed`.

| Skill | Needs | Where found | Managed? | Note |
|---|---|---|---|---|
| warden | for-warden (backtick+path), warden-core (path), warden-dev (backtick), warden-example (backtick) | `~/.kiro/crew/skills/warden` | no | review skill |
| warden-core | blast-radius (backtick+path), correct (backtick+path), for-warden (backtick+path), interrogate (backtick+path), no-comments (backtick+path), unslop (backtick+path), warden (backtick), warden-dev (backtick+path), warden-evals (backtick+path), warden-example (backtick), warden-formal-verification (backtick), warden-orchestrator (backtick+path), why (backtick+path), writing-for-agents (backtick+path) | `~/.kiro/crew/skills/warden-core` | no | review skill |
| warden-dev | codebase-design (backtick), create-formal-verification-skill (backtick), create-warden (backtick), diagnosing-bugs (backtick), example-pr-authoring (path), for-warden (backtick+path), how (backtick), principle-sequence-verifiable-units (backtick), principle-type-system-discipline (backtick), research (backtick), statechart (backtick), tdd (backtick), typescript-best-practices (backtick), warden (path), warden-core (path), warden-example (backtick), warden-formal-verification (backtick) | `~/.kiro/crew/skills/warden-dev` | no | review skill |
| warden-evals | warden (wording) | `~/.kiro/crew/skills/warden-evals` | no | review skill |
| warden-orchestrator | correct (backtick), create-formal-verification-skill (backtick), figure-it-out (backtick), grilling (backtick), in-your-own-words (backtick), ketchup (backtick), reply-like-me (backtick), research (backtick), show-me-your-work (backtick), statechart (backtick), to-questionnaire (backtick), warden (backtick+path), warden-core (backtick+path), warden-dev (backtick+path), warden-evals (backtick) | `~/.kiro/crew/skills/warden-orchestrator` | no | review skill |
| warden-formal-verification | for-warden (backtick), warden (backtick), warden-core (backtick) | `~/.kiro/crew/skills/warden-formal-verification` | no | review skill |
| create-warden | for-warden (backtick), warden (backtick), warden-core (path), warden-example (backtick) | `~/.kiro/crew/skills/create-warden` | no | review skill |
| for-warden | code-reviews (backtick+wording) | `~/.kiro/crew/skills/for-warden` | no | review skill |
| warden-example | example-pr-authoring (backtick), warden (backtick), warden-core (path) | `~/.kiro/crew/skills/warden-example` | no | project-specific: copied, never installed by a bundle |
| blast-radius | how (backtick), unslop (backtick), why (backtick) | `~/.kiro/crew/skills/blast-radius` | no | dependency, level 1 |
| correct | - | `~/.kiro/crew/skills/correct` | no | dependency, level 1 |
| interrogate | arena (wording), in-your-own-words (wording) | `~/.kiro/crew/skills/interrogate` | no | dependency, level 1 |
| no-comments | codebase-design (backtick), how (backtick), why (backtick) | `~/.kiro/crew/skills/no-comments` | no | dependency, level 1 |
| unslop | - | `~/.kiro/crew/skills/unslop` | no | dependency, level 1 |
| why | how (backtick), poteto-mode (wording) | `~/.kiro/crew/skills/why` | no | dependency, level 1 |
| writing-for-agents | - | `~/.kiro/crew/skills/writing-for-agents` | no | dependency, level 1 |
| codebase-design | - | `~/.kiro/crew/skills/codebase-design` | no | dependency, level 1 |
| create-formal-verification-skill | - | `~/.kiro/crew/skills/create-formal-verification-skill` | no | dependency, level 1 |
| diagnosing-bugs | - | `~/.kiro/crew/skills/diagnosing-bugs` | no | dependency, level 1 |
| how | poteto-mode (wording) | `~/.kiro/crew/skills/how` | no | dependency, level 1 |
| principle-sequence-verifiable-units | build-the-lever (wording), prove-it-works (wording) | `~/.kiro/crew/skills/principle-sequence-verifiable-units` | no | dependency, level 1 |
| principle-type-system-discipline | boundary-discipline (wording), encode-lessons-in-structure (wording), typescript-best-practices (backtick+wording) | `~/.kiro/crew/skills/principle-type-system-discipline` | no | dependency, level 1 |
| research | - | `~/.kiro/crew/skills/research` | no | dependency, level 1 |
| statechart | - | `~/.kiro/crew/skills/statechart` | no | dependency, level 1 |
| tdd | - | `~/.kiro/crew/skills/tdd` | no | dependency, level 1 |
| typescript-best-practices | boundary-discipline (wording), principle-type-system-discipline (wording) | `~/.kiro/crew/skills/typescript-best-practices` | no | dependency, level 1 |
| figure-it-out | architect (wording), encode-lessons-in-structure (wording), foundational-thinking (wording), laziness-protocol (wording), never-block-on-the-human (wording), poteto-mode (wording), principle-sequence-verifiable-units (wording), prove-it-works (wording), separate-before-serializing-shared-state (wording), show-me-your-work (wording) | `~/.kiro/crew/skills/figure-it-out` | no | dependency, level 1 |
| grilling | - | `~/.kiro/crew/skills/grilling` | no | dependency, level 1 |
| in-your-own-words | - | `~/.kiro/crew/skills/in-your-own-words` | no | dependency, level 1 |
| ketchup | - | `~/.kiro/crew/skills/ketchup` | no | dependency, level 1 |
| reply-like-me | - | `~/.kiro/crew/skills/reply-like-me` | no | dependency, level 1 |
| show-me-your-work | encode-lessons-in-structure (wording), poteto-mode (wording), unslop (wording) | `~/.kiro/crew/skills/show-me-your-work` | no | dependency, level 1 |
| to-questionnaire | - | `~/.kiro/crew/skills/to-questionnaire` | no | dependency, level 1 |
| code-reviews | - | `~/.kiro/crew/skills/code-reviews` | no | dependency, level 1 |

## Missing

- `architect`: named by figure-it-out; not in this package; install it yourself, or the step that names it is skipped.
- `arena`: named by interrogate; not in this package; install it yourself, or the step that names it is skipped.
- `boundary-discipline`: named by principle-type-system-discipline, typescript-best-practices; not in this package; install it yourself, or the step that names it is skipped.
- `build-the-lever`: named by principle-sequence-verifiable-units; not in this package; install it yourself, or the step that names it is skipped.
- `encode-lessons-in-structure`: named by figure-it-out, principle-type-system-discipline, show-me-your-work; not in this package; install it yourself, or the step that names it is skipped.
- `foundational-thinking`: named by figure-it-out; not in this package; install it yourself, or the step that names it is skipped.
- `laziness-protocol`: named by figure-it-out; not in this package; install it yourself, or the step that names it is skipped.
- `never-block-on-the-human`: named by figure-it-out; not in this package; install it yourself, or the step that names it is skipped.
- `poteto-mode`: named by figure-it-out, how, show-me-your-work, why; not in this package; install it yourself, or the step that names it is skipped.
- `prove-it-works`: named by figure-it-out, principle-sequence-verifiable-units; not in this package; install it yourself, or the step that names it is skipped.
- `separate-before-serializing-shared-state`: named by figure-it-out; not in this package; install it yourself, or the step that names it is skipped.

## What runs without a dependency

Read from the lines that name each one. The two main reviewers and the publish gate in
warden-core need none of them.

| If this is absent | The step that loses it | What still runs |
|---|---|---|
| reply-like-me | warden-orchestrator: the style of a reply to a human review comment | the reply; its content comes from the loop's findings |
| no-comments, unslop | warden-core step 2: read-only nit-pass checklists | the nit pass, without those lists |
| blast-radius | warden-core: one read-only pass on a risky PR | both main reviewers |
| interrogate | warden-core: the final pass on a risky PR | both main reviewers; the publish gate then rests on them alone |
| why | warden-core step 5: why an old decision exists | the review; the question goes to the user |
| correct | warden-core and warden-orchestrator: drafting a check for a repeated miss | the review; the miss stays a prose flag |
| writing-for-agents | warden-core: the monthly skill tidy-up | everything else |
| code-reviews | for-warden: handing the description to the code review tool (`gh`) | writing the description; posting is manual |
| warden-example | warden: the template for a project overlay | the generic checklist in `warden` |
| warden-dev's helpers (tdd, how, statechart, research, ...) | warden-dev: the matching writer step | the writer; it skips that helper |
