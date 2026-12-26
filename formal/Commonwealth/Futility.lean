namespace Futility

/-- An accepted transfer changes custody only. -/
structure File where
  owner : Nat
  filed : Nat
  cutoff : Nat
  burden : Nat

def transfer (f : File) (nextOffice : Nat) (accepted capable complete : Bool) : File :=
  if accepted && capable && complete then { f with owner := nextOffice } else f

theorem unchangedClock (f : File) (n : Nat) (a b c : Bool) :
    (transfer f n a b c).filed = f.filed ∧
    (transfer f n a b c).cutoff = f.cutoff ∧
    (transfer f n a b c).burden = f.burden := by
  unfold transfer
  split <;> exact ⟨rfl, rfl, rfl⟩

theorem noAbandonment (f : File) (n : Nat) (b c : Bool) :
    transfer f n false b c = f := by simp [transfer]

theorem missingFile (f : File) (n : Nat) (a b : Bool) :
    transfer f n a b false = f := by simp [transfer]

/-- First component measures the response. Second calls for independent
    intervention. Third preserves delivery obligations. All times are elapsed
    from the original receipt. The cutoff is inclusive. -/
def assess (substantive contested obstruction owed delivered : Bool)
    (reply reserve cutoff now acknowledgments : Nat) : Bool × Bool × Bool :=
  let _ := acknowledgments
  let useful := substantive && decide (reply ≤ now) && decide (reply + reserve ≤ cutoff)
  let pending := owed && !delivered
  let intervene := obstruction || contested ||
    (!useful && decide (cutoff ≤ now + reserve)) || (pending && decide (cutoff ≤ now))
  (useful, intervene, pending)

theorem activityIrrelevant (s c o w d : Bool) (r b k n x y : Nat) :
    assess s c o w d r b k n x = assess s c o w d r b k n y := rfl

theorem acknowledgmentOnly (c o w d : Bool) (r b k n x : Nat) :
    (assess false c o w d r b k n x).1 = false := by simp [assess]

theorem tooLate (s c o w d : Bool) (r b k n x : Nat) (h : k < r + b) :
    (assess s c o w d r b k n x).1 = false := by
  have no : ¬ r + b ≤ k := by omega
  simp [assess, no]

theorem interveneInTime (c o w d : Bool) (r b k n x : Nat) (h : k ≤ n + b) :
    (assess false c o w d r b k n x).2.1 = true := by simp [assess, h]

theorem circuitBreaker (s c w d : Bool) (r b k n x : Nat) :
    (assess s c true w d r b k n x).2.1 = true := by simp [assess]

theorem disputed (s o w d : Bool) (r b k n x : Nat) :
    (assess s true o w d r b k n x).2.1 = true := by simp [assess]

theorem promiseOutstanding (s c o : Bool) (r b k n x : Nat) :
    (assess s c o true false r b k n x).2.2 = true := by simp [assess]

example : assess true false false false false 7 3 10 7 0 = (true, false, false) := by decide
example : assess true false false true false 7 3 10 10 0 = (true, true, true) := by decide

end Futility
