namespace Dependence

/-- Same population and horizon. First pair is revenue and cost under persistence,
    second pair under verified improvement. Third result concerns the funding
    design only, never eligibility for care. -/
def assess (matched independent safe clean : Bool) (r c s d : Nat) :
    Bool × Bool × Bool :=
  let loss := decide (s + c < r + d)
  let cliff := decide (c ≤ r) && decide (s < d)
  (matched && loss, matched && cliff,
   matched && independent && safe && clean && !loss && decide (d ≤ s))

theorem cliffImpliesLoss (r c s d : Nat) (before : c ≤ r) (after : s < d) :
    s + c < r + d := by omega

theorem lossBlocks (m i a k : Bool) (r c s d : Nat) (loss : s + c < r + d) :
    (assess m i a k r c s d).2.2 = false := by simp [assess, loss]

theorem auditRequired (m a k : Bool) (r c s d : Nat) :
    (assess m false a k r c s d).2.2 = false := by simp [assess]

theorem protectResidents (m i k : Bool) (r c s d : Nat) :
    (assess m i false k r c s d).2.2 = false := by simp [assess]

theorem missingEvidence (i a k : Bool) (r c s d : Nat) :
    assess false i a k r c s d = (false, false, false) := by simp [assess]

theorem unresolvedDiversion (m i a : Bool) (r c s d : Nat) :
    (assess m i a false r c s d).2.2 = false := by simp [assess]

/-- Minimum extra revenue for a nonnegative margin no lower than before.
    This is a sensitivity bound, not a right to compensation. -/
def gap (r c s d : Nat) : Nat := max (d - s) (r + d - (s + c))

theorem exactThreshold (r c s d bridge : Nat) :
    gap r c s d ≤ bridge ↔ d ≤ s + bridge ∧ r + d ≤ s + bridge + c := by
  unfold gap
  by_cases h : d - s ≤ r + d - (s + c)
  · rw [Nat.max_eq_right h]
    omega
  · rw [Nat.max_eq_left (show r + d - (s + c) ≤ d - s by omega)]
    omega

theorem equalOverhead (r c s d x : Nat) :
    s + (c + x) < r + (d + x) ↔ s + c < r + d := by omega

theorem lowerReceiptsCanPass :
    assess true true true true 100 90 70 60 = (false, false, true) := by decide

end Dependence
