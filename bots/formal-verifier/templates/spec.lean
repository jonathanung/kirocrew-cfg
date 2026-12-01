/-!
# <Spec title: the property in a few words>

Models: <package>: <path/to/File.java>, `<Class.method>` (lines <a>-<b>), <second region if any>.
Property: <one sentence a reviewer can check>.
Assumptions (not proved): <what the model takes on trust, e.g. "the client stops a call at its timeout">.
Planted bug: the `@plant` line below. `tools/planted_bug.py` swaps it and expects a red build.
map.json entry: `<spec id>` (sha256 per region).
-/
namespace FV.<Area>.<SpecName>

-- 1. Model: the smallest copy of the code's decision. Same names as the code where possible.
def decide (x : Nat) : Bool :=
  x < 10 -- @plant: x < 10 ==> x ≤ 10

-- 2. Theorems: the property, then any lemma it needs. No `sorry`, no `axiom`, no `native_decide`.
theorem property (x : Nat) (h : decide x = true) : x < 10 := by
  unfold decide at h
  simpa using h

-- 3. Real cases from the code or its tests.
#guard decide 9 = true
#guard decide 10 = false

end FV.<Area>.<SpecName>
