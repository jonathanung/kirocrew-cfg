/-!
# Example spec: a debit never overdraws

Models: `Ledger.debit` (a made-up service; replace with your package, path, symbol and
line range when you copy this file). Amounts are whole cents, so `Nat` fits.
Property: a debit that succeeds keeps money: new balance + amount = old balance.
A debit that would overdraw is refused.
Assumptions (not proved): one writer per account (no race); amounts fit in 63 bits.
Planted bug: the `@plant` line below. `tools/planted_bug.py` swaps it and expects a red build.
-/
namespace FV.Examples.LedgerDebit

structure Account where
  balance : Nat
  deriving Repr, DecidableEq

def debit (a : Account) (amount : Nat) : Option Account :=
  if amount ≤ a.balance -- @plant: amount ≤ a.balance ==> amount ≤ a.balance + 1
  then some ⟨a.balance - amount⟩ else none

theorem debit_keeps_money (a b : Account) (amount : Nat) (h : debit a amount = some b) :
    b.balance + amount = a.balance := by
  unfold debit at h
  split at h
  · cases h
    simp only
    omega
  · cases h

theorem debit_refuses_overdraw (a : Account) (amount : Nat) (h : a.balance < amount) :
    debit a amount = none := by
  unfold debit
  split
  · omega
  · rfl

#guard debit ⟨500⟩ 200 = some ⟨300⟩
#guard debit ⟨500⟩ 500 = some ⟨0⟩
#guard debit ⟨500⟩ 501 = none

end FV.Examples.LedgerDebit
