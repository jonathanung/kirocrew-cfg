#!/usr/bin/env bash
# Draft for for-warden scripts/check-description.sh. Not installed. Waits for OK.
# Usage: check-description.sh DESCRIPTION.md   (exit 0 = pass, 1 = fail)
set -u
f="${1:?usage: check-description.sh DESCRIPTION.md}"
fail=0
say() { echo "FAIL: $*"; fail=1; }

words=$(awk '/^```/{c=!c;next} !c && !/^\|/ && !/^(Depends on|AI-assisted)/' "$f" | wc -w)
[ "$words" -le 200 ] || say "$words words (limit 200)"

allowed='^## (What changed|Why we are making this change|Alternatives & Tradeoffs|How to test / Test results and coverage)$'
while IFS= read -r h; do
  [[ "$h" =~ $allowed ]] || say "extra heading: $h"
done < <(grep -E '^#{1,6} ' "$f")
n=$(grep -c -E "$allowed" "$f")
[ "$n" -eq 4 ] || say "expected the 4 headings, found $n"

grep -n -i -E '^- *r[0-9]+( |:|\()|revision [0-9]|\bin r[0-9]+\b|addresses review feedback|per (review|reviewer)' "$f" \
  | sed 's/^/revision history: /' | while IFS= read -r l; do echo "FAIL: $l"; done
grep -q -i -E '^- *r[0-9]+( |:|\()|revision [0-9]|\bin r[0-9]+\b|addresses review feedback|per (review|reviewer)' "$f" && fail=1

awk '/^```/{c=!c;next} !c' "$f" | sed 's/`[^`]*`//g' | grep -n -o -E '\b(A[0-9]{1,3}|Defect [0-9]+|item [0-9]+|Design [0-9]+(\.[0-9]+)*)\b' \
  | sed 's/^/bare id: /' | while IFS= read -r l; do echo "FAIL: $l"; done
awk '/^```/{c=!c;next} !c' "$f" | sed 's/`[^`]*`//g' | grep -q -E '\b(A[0-9]{1,3}|Defect [0-9]+|item [0-9]+|Design [0-9]+(\.[0-9]+)*)\b' && fail=1

[ "$fail" -eq 0 ] && echo "PASS: $words words"
exit "$fail"
