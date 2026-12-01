#!/usr/bin/env bash
# Usage: precheck.sh <base-ref> [DESCRIPTION.md]
# Checks lines added since <base-ref>. Exit 1 on any hit; the builder fixes them before review.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
base="${1:?base ref}"
desc="${2:-}"
[ -n "$desc" ] && desc="$(cd "$(dirname "$desc")" && pwd)/$(basename "$desc")"
cd "$(git rev-parse --show-toplevel)" || { echo "FAIL [not in a git repo]"; exit 1; }
fail=0

added() { git diff -U0 "$base" -- "$@" | awk '/^\+\+\+ /{f=substr($0,7);next} /^\+/{print f": "substr($0,2)}'; }
hit() { echo "FAIL [$1]"; echo "$2" | sed 's/^/  /'; fail=1; }
warn() { echo "WARN [$1] (reviewer decides)"; echo "$2" | sed 's/^/  /'; }

src=(':(glob)**/*.ts' ':(glob)**/*.tsx' ':(glob)**/*.java' ':(glob)**/*.kt' ':(exclude)**/*.test.ts' ':(exclude)**/*.test.tsx')
tsx=(':(glob)**/*.ts' ':(glob)**/*.tsx')

out=$(added "${tsx[@]}" | grep -E '\buse(Layout)?Effect\s*\(' )
[ -n "$out" ] && hit "useEffect" "$out"

out=$(added "${src[@]}" | grep -E '^[^:]+: \s*(//|/\*|\*( |/|$))' | grep -vE 'eslint-disable|@ts-expect-error|Copyright|SPDX' )
[ -n "$out" ] && hit "new code comment" "$out"

out=$(added "${tsx[@]}" | grep -E '\?\?\s*\[\]' )
[ -n "$out" ] && hit "?? [] (check the field is optional)" "$out"

out=$(added "${src[@]}" | grep -E '\b(A[0-9]{1,3}|Defect [0-9]+|Design [0-9]+\.[0-9]+)\b' )
[ -n "$out" ] && warn "bare id" "$out"

out=$(added "${tsx[@]}" | grep -E '\[0\]\s*(;|\)|,|$)' | grep -vE 'test' )
[ -n "$out" ] && warn "possible silent [0] fallback" "$out"

ui=$(git diff --name-only "$base" -- ':(glob)**/*.tsx' ':(exclude)**/*.test.tsx')
if [ -n "$ui" ]; then
  if [ -z "$desc" ]; then
    hit "UI change: pass DESCRIPTION.md so screenshots can be checked" "$ui"
  elif ! grep -qiE '!\[|screenshot|\.png|\.gif' "$desc"; then
    hit "UI change with no before/after screenshot in the description" "$ui"
  fi
fi

if [ -n "$desc" ]; then
  checker="$here/../../for-warden/scripts/check-description.sh"
  [ -f "$checker" ] || checker="$HOME/.kiro/crew/skills/for-warden/scripts/check-description.sh"
  bash "$checker" "$desc" || fail=1
fi

[ $fail -eq 0 ] && echo "PASS: precheck"
exit $fail
