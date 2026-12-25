namespace Desires

/-- Additional vetoes on an otherwise authorized proposal. -/
def renewal (prior independent reported actual : Bool) : Bool :=
  prior && independent && reported && actual

def assent (prior steered disclosed alternatives safeExit : Bool)
    (lastInfluence confirmed minimumWait : Nat) : Bool :=
  prior && disclosed && alternatives && safeExit &&
    (!steered || decide (lastInfluence + minimumWait < confirmed))

def purpose (prior current : Bool) (chosen proposed : Nat) : Bool :=
  prior && current && decide (chosen = proposed)

def timeShare (prior freelyAgreed : Bool) (beforeTime afterTime floorTime : Nat) : Bool :=
  prior && decide (floorTime ≤ afterTime) &&
    (decide (beforeTime ≤ afterTime) || freelyAgreed)

def care (prior safeguarded remedy : Bool) (reach capacity : Nat) : Bool :=
  prior && safeguarded && remedy && decide (reach ≤ capacity)

theorem finished (p i r : Bool) : renewal p i r false = false := by
  simp [renewal]

theorem selfReview (p r a : Bool) : renewal p false r a = false := by
  simp [renewal]

theorem tooEarly (p d a s : Bool) (t c w : Nat) (h : c ≤ t + w) :
    assent p true d a s t c w = false := by
  simp [assent, Nat.not_lt_of_ge h]

theorem noSubstitution (p c : Bool) (x y : Nat) (h : x ≠ y) :
    purpose p c x y = false := by
  simp [purpose, h]

theorem noForcedLoss (p : Bool) (x y f : Nat) (h : y < x) :
    timeShare p false x y f = false := by
  have lost : ¬ x ≤ y := by omega
  simp [timeShare, lost]

theorem floorProtected (p a : Bool) (x y f : Nat) (h : y < f) :
    timeShare p a x y f = false := by
  have lost : ¬ f ≤ y := by omega
  simp [timeShare, lost]

theorem insufficientCare (p a r : Bool) (x y : Nat) (h : y < x) :
    care p a r x y = false := by
  have lost : ¬ x ≤ y := by omega
  simp [care, lost]

theorem greaterReach (p a r : Bool) (x y z : Nat) (h : x ≤ y)
    (ok : care p a r y z = true) : care p a r x z = true := by
  simp only [care, Bool.and_eq_true, decide_eq_true_eq] at ok ⊢
  exact ⟨ok.1, Nat.le_trans h ok.2⟩

def allPass (a b c d e : Bool) : Bool := a && b && c && d && e

theorem noCompensation (a b c d e : Bool) (h : allPass a b c d e = true) :
    a = true ∧ b = true ∧ c = true ∧ d = true ∧ e = true := by
  simp only [allPass, Bool.and_eq_true] at h
  exact ⟨h.1.1.1.1, h.1.1.1.2, h.1.1.2, h.1.2, h.2⟩

example : allPass (renewal true true true true)
    (assent true true true true true 2 5 2)
    (purpose true true 4 4) (timeShare true true 8 7 6)
    (care true true true 3 3) = true := by decide

end Desires
