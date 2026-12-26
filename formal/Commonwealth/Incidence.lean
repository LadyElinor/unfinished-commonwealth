namespace Incidence

/-- Single obligation, one cut-off. Principal is partitioned by destination.
    The last three inputs are comparable resource costs, excluding principal. -/
def assess (verified equivalent independent : Bool)
    (due paid held diverted baseline actual shifted : Nat) : Bool × Bool × Bool :=
  let traced := verified && decide (paid + held + diverted = due)
  let delivered := traced && decide (paid = due)
  (traced, delivered, delivered && equivalent && independent &&
    decide (actual + shifted < baseline))

theorem custodyOrDiversion (v e i : Bool) (d p h r b a s : Nat)
    (gap : 0 < h + r) : (assess v e i d p h r b a s).2.1 = false := by
  by_cases equal : p = d
  · have bad : p + h + r ≠ d := by omega
    simp [assess, bad]
  · simp [assess, equal]

theorem noCreditForShortfall (v e i : Bool) (d p h r b a s : Nat)
    (gap : p < d) : (assess v e i d p h r b a s).2.2 = false := by
  simp [assess, Nat.ne_of_lt gap]

theorem noSelfCertification (v e : Bool) (d p h r b a s : Nat) :
    (assess v e false d p h r b a s).2.2 = false := by simp [assess]

theorem exportedCost (v e i : Bool) (d p h r b a s : Nat)
    (bound : b ≤ a + s) : (assess v e i d p h r b a s).2.2 = false := by
  simp [assess, Nat.not_lt_of_ge bound]

theorem residual (d p h r : Nat) (balance : p + h + r = d) :
    d - p = h + r := by omega

theorem shiftCustodian (v e i : Bool) (d p h r x b a s : Nat) :
    assess v e i d p (h + x) r b a s = assess v e i d p h (x + r) b a s := by
  simp [assess, Nat.add_assoc]

theorem genuine (d b a s : Nat) (gain : a + s < b) :
    assess true true true d d 0 0 b a s = (true, true, true) := by
  simp [assess, gain]

end Incidence
