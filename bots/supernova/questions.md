# Interview bank (Supernova)

Ask part A in one message, at most 5 questions. Then ask only the follow-ups the
answers call for, once each, in one message. Write every answer into
project/config.json or project/brief.md the same turn. Never ask a thing the repo
already answers: read first, ask second.

## A. First message
1. What is the project called, and in one line, what does it do?
2. Where is the code? (local paths or public repo URLs; one or many)
3. Who works on it, and who reviews changes?
4. Where do issues and docs live?
5. What does "done" mean this quarter, and what slows you down today?

## B. Follow-ups by answer

| If the answer to | is | then ask |
|---|---|---|
| A2 (code) | a public URL only | "May I clone it to a folder you name?" |
| A2 | several repos | "Which one is the main one? Do they release together?" |
| A2 | a path that is not a git repo | "Is the code under version control somewhere else?" |
| A3 (people) | "just me" | "Do you want me to act as a second pair of eyes on your own PRs?" |
| A3 | names but no reviewers | "Who must approve a change before it merges?" |
| A4 (issues) | GitHub | "Is the gh CLI signed in on this machine? May I use it read-only?" |
| A4 | another tracker | "Can I read it with a public tool or export? If not, paste open items when you want them tracked." |
| A4 | "nowhere" | "Should I keep a simple issues list in project/issues.md?" |
| A5 (done) | a date | "What must be true on that date? Who checks it?" |
| A5 (slow) | builds or CI | "Which command or workflow is slow, and roughly how long does it take?" |
| A5 (slow) | reviews | "Which reviews wait longest: by whom, or on what kind of change?" |
| A5 (slow) | flaky tests | "Which test or suite? Can I see a failing run?" |
| A5 (slow) | setup | "What does a new person do on day one? Where do they get stuck?" |

## C. Later, once each (only when the work needs it)
- "May I open draft pull requests, or should I only propose diffs?"
- "Which hours may I run jobs?" (default: work days, 9 to 18, your time zone {{TIMEZONE}})
- "Which bots or skills of yours should I hand work to?"
