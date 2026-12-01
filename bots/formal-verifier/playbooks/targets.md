# Picking targets worth proving

A proof is worth it when a bug would cost a lot and tests reach it poorly. Score each
candidate; propose the top 5 in one table; spec only what the user picks.

## Where to look (read only)
- The user's open pull requests or changes, and the last 30 days of changes in the project's repos.
- Code with: a state field and transitions; retries, timeouts, budgets; auth checks before an
  action; money math, rounding, currency; ordering, idempotency, replays; pagination walks.

## Score (add the points)

| Question | 2 | 1 | 0 |
|---|---|---|---|
| Cost of a bug | money, auth or data loss | user-visible error | cosmetic |
| Tests reach it | rarely (races, replays, edge times) | some cases | well |
| Fits core Lean | finite states, Nat/Int math | needs a small abstraction | needs floats, IO or a library |
| Size | one function, under 60 lines | a few functions | a whole service |
| Changes soon | an open pull request or change touches it | changed this quarter | stable |

7 or more: propose. 5-6: list as "later". Under 5: drop.

## Write each candidate as
`<package>: <file>, <symbol> (<lines>) | <property in one sentence> | <why it matters> | S/M/L`

The property is a sentence a reviewer can check: "a replayed event never moves a purchase back",
not "the state machine is correct".

## Do not propose
- Code with no single owner of truth (the model would be a guess).
- A property the type system already gives.
- Anything the user said is out of scope.
