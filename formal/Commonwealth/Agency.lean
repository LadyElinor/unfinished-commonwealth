namespace Agency

/-- A working route, tested at the same support requirement.
    Cost is upfront burden, dates are inclusive service days. -/
def usable (works : Bool) (cost budget start last : Nat) : Bool :=
  works && decide (cost ≤ budget) && decide (start ≤ last + 1)

/-- First result is a controlled loss of an option relative to a matched design.
    Second is readiness for a particular requested transfer. -/
def screen (reviewed controls current alternative requested : Bool) : Bool × Bool :=
  (reviewed && controls && !current && alternative, reviewed && current && requested)

theorem distinct (r c x y q : Bool) (flag : (screen r c x y q).1 = true) :
    (screen r c x y q).2 = false := by
  cases x <;> simp_all [screen]

theorem noCompulsion (r c x y : Bool) :
    (screen r c x y false).2 = false := by simp [screen]

theorem noExaminer (c x y q : Bool) :
    screen false c x y q = (false, false) := by simp [screen]

theorem commonScarcity (r c q : Bool) :
    (screen r c false false q).1 = false := by simp [screen]

theorem noControl (r x y q : Bool) :
    (screen r false x y q).1 = false := by simp [screen]

theorem interruption (w : Bool) (p b s l : Nat) (gap : l + 1 < s) :
    usable w p b s l = false := by simp [usable, Nat.not_le_of_lt gap]

theorem cheaperEarlier (p b s l p' s' : Nat) (ok : usable true p b s l = true)
    (cheaper : p' ≤ p) (sooner : s' ≤ s) : usable true p' b s' l = true := by
  simp [usable] at ok ⊢
  omega

theorem exactExtension (s l extra : Nat) :
    s ≤ (l + extra) + 1 ↔ s - (l + 1) ≤ extra := by omega

theorem feeBarrier (p b s l : Nat) (high : b < p) (ready : s ≤ l + 1) :
    (screen true true (usable true p b s l) (usable true 0 b s l) false).1 = true := by
  simp [screen, usable, Nat.not_le_of_lt high, ready]

end Agency
