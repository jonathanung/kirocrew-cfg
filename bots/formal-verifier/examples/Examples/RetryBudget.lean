/-!
# Example spec: a retry budget

Models: `RetryPolicy.shouldRetry` (a made-up service; replace with your package, path,
symbol and line range when you copy this file).
Property: when every call fails, the caller makes exactly `maxAttempts` calls, never more.
Assumptions (not proved): each call returns (no hang); attempts are counted from 0.
Planted bug: the `@plant` line below. `tools/planted_bug.py` swaps it and expects a red build.
-/
namespace FV.Examples.RetryBudget

def maxAttempts : Nat := 3

/-- Retry while one more attempt still fits the budget. -/
def shouldRetry (attempt : Nat) : Bool :=
  attempt + 1 < maxAttempts -- @plant: attempt + 1 < maxAttempts ==> attempt < maxAttempts

/-- Calls made when every call fails, starting at `attempt`, with `fuel` as a loop bound. -/
def callsWhenAllFail (attempt : Nat) : Nat → Nat
  | 0 => 0
  | fuel + 1 => if shouldRetry attempt then 1 + callsWhenAllFail (attempt + 1) fuel else 1

/-- The worst case: every call fails. Any fuel above the budget gives the same count. -/
theorem all_fail_calls_eq_max : callsWhenAllFail 0 10 = maxAttempts := by decide

theorem all_fail_calls_le_max : callsWhenAllFail 0 10 ≤ maxAttempts := by decide

/-- Never retry past the budget. -/
theorem no_retry_at_budget (a : Nat) (h : maxAttempts ≤ a + 1) : shouldRetry a = false := by
  unfold shouldRetry
  simp only [decide_eq_false_iff_not, Nat.not_lt]
  exact h

-- Real cases, checked against the code's own tests.
#guard callsWhenAllFail 0 1 = 1
#guard shouldRetry 0 = true
#guard shouldRetry 2 = false

end FV.Examples.RetryBudget
