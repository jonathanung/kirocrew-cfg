/-!
# Example spec: an order status machine that never moves back

Models: `OrderStatus.next` (a made-up service; replace with your package, path, symbol and
line range when you copy this file).
Property: a re-sent event never moves an order back, and a refunded order never changes.
Assumptions (not proved): events arrive one at a time per order.
Planted bug: the `@plant` line below. `tools/planted_bug.py` swaps it and expects a red build.
-/
namespace FV.Examples.OrderStatus

inductive Status where
  | pending | paid | shipped | refunded
  deriving Repr, DecidableEq

inductive Event where
  | pay | ship | refund
  deriving Repr, DecidableEq

def rank : Status → Nat
  | .pending => 0 | .paid => 1 | .shipped => 2 | .refunded => 3

def next : Status → Event → Status
  | .pending, .pay => .paid
  | .paid, .ship => .shipped
  | .paid, .refund => .refunded
  | .shipped, .refund => .refunded
  | .refunded, _ => .refunded -- @plant: .refunded, _ => .refunded ==> .refunded, _ => .paid
  | s, _ => s

theorem never_back (s : Status) (e : Event) : rank s ≤ rank (next s e) := by
  cases s <;> cases e <;> decide

theorem refunded_is_final (e : Event) : next .refunded e = .refunded := by
  cases e <;> rfl

theorem replay_is_noop (s : Status) (e : Event) : next (next s e) e = next s e := by
  cases s <;> cases e <;> rfl

#guard next .pending .pay = .paid
#guard next .paid .pay = .paid

end FV.Examples.OrderStatus
