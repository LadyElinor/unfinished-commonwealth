namespace Chilling

/-- Only a claim about tested reporting conditions. Never authority to act
    against a person. Complaint volume deliberately carries no warrant. -/
def ready (prior independent confidential voluntary reachable answered : Bool)
    (latest repaired first followup now expires complaints : Nat) : Bool :=
  let _ := complaints
  prior && independent && confidential && voluntary && reachable && answered &&
    decide (latest < repaired) && decide (repaired < first) &&
    decide (first < followup) && decide (followup ≤ now) && decide (now < expires)

theorem silenceCannotClear (p i c v r a : Bool) (l d f g n e x y : Nat) :
    ready p i c v r a l d f g n e x = ready p i c v r a l d f g n e y := rfl

theorem noOverride (i c v r a : Bool) (l d f g n e k : Nat) :
    ready false i c v r a l d f g n e k = false := by simp [ready]

theorem noSelfCertification (p c v r a : Bool) (l d f g n e k : Nat) :
    ready p false c v r a l d f g n e k = false := by simp [ready]

theorem privacy (p i v r a : Bool) (l d f g n e k : Nat) :
    ready p i false v r a l d f g n e k = false := by simp [ready]

theorem noForcedSurvey (p i c r a : Bool) (l d f g n e k : Nat) :
    ready p i c false r a l d f g n e k = false := by simp [ready]

theorem noDeadEnd (p i c v r : Bool) (l d f g n e k : Nat) :
    ready p i c v r false l d f g n e k = false := by simp [ready]

theorem reopen (p i c v r a : Bool) (l d f g n e k : Nat) (h : d ≤ l) :
    ready p i c v r a l d f g n e k = false := by
  simp [ready, Nat.not_lt_of_ge h]

theorem noSingleVisit (p i c v r a : Bool) (l d f n e k : Nat) :
    ready p i c v r a l d f f n e k = false := by simp [ready]

theorem expiry (p i c v r a : Bool) (l d f g n e k : Nat) (h : e ≤ n) :
    ready p i c v r a l d f g n e k = false := by
  simp [ready, Nat.not_lt_of_ge h]

/-- A simple counting model. Seen reports are compatible with arbitrarily
    many additional unreported events, even when every report is genuine. -/
def observed (events silent : Nat) := events - silent

theorem indistinguishable (reports hidden : Nat) :
    observed (reports + hidden) hidden = observed reports 0 := by
  unfold observed
  omega

theorem noExactCount (estimate : Nat → Nat) :
    ¬ (∀ events hidden : Nat, hidden ≤ events →
      estimate (observed events hidden) = hidden) := by
  intro h
  have x : estimate 0 = 0 := h 0 0 (by decide)
  have y : estimate 0 = 1 := h 1 1 (by decide)
  omega

example : ready true true true true true true 2 3 4 5 5 6 0 = true := by decide
end Chilling
