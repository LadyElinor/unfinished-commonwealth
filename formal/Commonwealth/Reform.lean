import Std

namespace Reform

/-- Like-for-like prices, nonnegative units, common horizon. Not a legality test. -/
def costPressure (inside platform supplier other : Nat) : Bool :=
  decide (inside < platform + supplier + other)

/-- The screen concerns correction evidence, not renewal, punishment or transfer. -/
def closure (reviewed comparable safeguarded complete works objectionsClear : Bool) : Bool :=
  reviewed && comparable && safeguarded && complete && works && objectionsClear

/-- Eligibility for examining a negative observation, not evidence that the thing is absent. -/
def absenceEligible (reviewed feasible independentChannel populationKnown objectionsClear : Bool) : Bool :=
  reviewed && feasible && independentChannel && populationKnown && objectionsClear

theorem closureRequiresAll (r c p d w o : Bool)
    (h : closure r c p d w o = true) :
    r = true ∧ c = true ∧ p = true ∧ d = true ∧ w = true ∧ o = true := by
  simp only [closure, Bool.and_eq_true] at h
  exact ⟨h.1.1.1.1.1, h.1.1.1.1.2, h.1.1.1.2, h.1.1.2, h.1.2, h.2⟩

theorem missingCohort (r c p w o : Bool) : closure r c p false w o = false := by
  simp [closure]

theorem unresolvedObjection (r c p d w : Bool) : closure r c p d w false = false := by
  simp [closure]

theorem opportunityRequired (r i d o : Bool) : absenceEligible r false i d o = false := by
  simp [absenceEligible]

theorem independentChannelRequired (r f d o : Bool) : absenceEligible r f false d o = false := by
  simp [absenceEligible]

theorem hiddenPopulationBlocks (r f i o : Bool) : absenceEligible r f i false o = false := by
  simp [absenceEligible]

theorem pressureMonotone (inside p s o p' s' o' : Nat)
    (hp : p ≤ p') (hs : s ≤ s') (ho : o ≤ o')
    (h : costPressure inside p s o = true) :
    costPressure inside p' s' o' = true := by
  simp [costPressure] at h ⊢
  omega

theorem noPriceDisadvantageAtEquality (inside p s o : Nat)
    (h : inside = p + s + o) : costPressure inside p s o = false := by
  simp [costPressure, h]

end Reform
