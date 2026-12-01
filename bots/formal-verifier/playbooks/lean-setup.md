# Lean setup (no Mathlib)

Core Lean 4 is enough for state machines, retries, counters and money in whole cents.
No Mathlib and no Batteries: the build stays offline and takes seconds.

## Install (ask the user first)
It downloads about 3 GB into `~/.elan` and adds one PATH line to the shell profiles. No sudo.

```
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o elan-init.sh
sha256sum elan-init.sh          # show the user; keep the number in the report
sh elan-init.sh -y --default-toolchain stable
export PATH="$HOME/.elan/bin:$PATH"
lean --version && lake --version
```

Undo: `elan self uninstall`, then remove the PATH line from the shell profiles.

## Project
Start from `kirobot/examples/` (copy it to `specs/`):

| File | Why |
|---|---|
| `lean-toolchain` | pins one Lean version; a job never lets lake download another |
| `lakefile.toml` | `warningAsError = true` (a `sorry` fails the build), `autoImplicit = false` |
| `Examples/Audit.lean` | `#fv_audit`: fails on any axiom beyond `propext`, `Classical.choice`, `Quot.sound` |
| `Examples.lean` | imports every spec, then the audit |

Rename `Examples` to your own library name when you like; keep the `FV.` namespace prefix,
because the audit checks theorems under `FV`.

## Check it
```
cd specs && lake build                       # green, and the audit prints its theorem count
python3 ../kirobot/tools/planted_bug.py .    # every @plant and both probes turn it red
```

## Tactics that need no library
`decide` (closed, finite facts), `omega` (linear Nat/Int arithmetic), `simp`, `cases`, `induction`,
`split`, `unfold`. Model money as `Nat` or `Int` cents, never floats. Bound loops with a fuel argument.
