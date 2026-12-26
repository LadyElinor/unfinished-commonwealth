namespace Obstruction

/-- All values share one scale. The outside option is normalized to zero.
    A tie supplies no strict prediction about pursuit. -/
def screen (controls equivalent worse : Bool)
    (baseValue baseCost value cost cash liquid gain loss : Nat) : Bool × Bool × Bool :=
  let burden := decide (value < cost) || decide (liquid < cash)
  let reversed := decide (baseCost < baseValue) && burden
  (burden, reversed, reversed && controls && equivalent && worse && decide (loss < gain))

theorem noLostCorrection (a b : Bool) (x y v w c l g h : Nat) :
    (screen a b false x y v w c l g h).2.2 = false := by simp [screen]

theorem tiedChallenger (a b : Bool) (x y v c l g h : Nat) (afford : c ≤ l) :
    (screen a b true x y v v c l g h).1 = false := by
  simp [screen, Nat.not_lt_of_ge afford]

theorem noStrictGain (a b : Bool) (x y v w c l g h : Nat) (bound : g ≤ h) :
    (screen a b true x y v w c l g h).2.2 = false := by
  simp [screen, Nat.not_lt_of_ge bound]

theorem noControl (b : Bool) (x y v w c l g h : Nat) :
    (screen false b true x y v w c l g h).2.2 = false := by simp [screen]

theorem unmatched (a : Bool) (x y v w c l g h : Nat) :
    (screen a false true x y v w c l g h).2.2 = false := by simp [screen]

theorem alreadyUnattractive (a b : Bool) (x y v w c l g h : Nat) (bound : x ≤ y) :
    (screen a b true x y v w c l g h).2.1 = false := by
  simp [screen, Nat.not_lt_of_ge bound]

theorem cashBarrier (a b : Bool) (x y v w c l g h : Nat) (short : l < c) :
    (screen a b true x y v w c l g h).1 = true := by simp [screen, short]

theorem viable (a b : Bool) (x y v w c l g h : Nat) (net : w ≤ v) (fund : c ≤ l) :
    (screen a b true x y v w c l g h).1 = false := by
  simp [screen, Nat.not_lt_of_ge net, Nat.not_lt_of_ge fund]

theorem risingBurden (v w w' : Nat) (lost : v < w) (more : w ≤ w') : v < w' :=
  Nat.lt_of_lt_of_le lost more

/-- Retained rents and avoided exposure versus implementation and sanctions.
    Reversing the advantage requires the cost to reach the beneficiary. -/
theorem internalize (rents avoided admin penalty : Nat)
    (enough : rents + avoided ≤ admin + penalty) :
    ¬ admin + penalty < rents + avoided := Nat.not_lt_of_ge enough

theorem strictPair (x y v w c l g h : Nat) (start : y < x)
    (stop : v < w) (benefit : h < g) :
    (screen true true true x y v w c l g h).2.2 = true := by
  simp [screen, start, stop, benefit]

/-- Cross-multiplied receipts and costs, with per-thousand probabilities. -/
def receipts (p automatic value credit : Nat) : Nat :=
  60 * value * (p - automatic) + 60000 * credit

def costs (fee other minutes wage : Nat) : Nat :=
  1000 * (60 * (fee + other) + minutes * wage)

theorem extraMinutes (f c a b w : Nat) (ordered : a ≤ b) :
    costs f c a w ≤ costs f c b w :=
  by
    have h := Nat.mul_le_mul_right w ordered
    unfold costs
    omega

theorem workedThreshold :
    costs 10 5 194 20 < receipts 800 0 100 0 ∧
    costs 10 5 195 20 = receipts 800 0 100 0 ∧
    receipts 800 0 100 0 < costs 10 5 196 20 := by decide

theorem reimbursedButExcluded :
    costs 60 5 30 20 < receipts 800 0 100 60 ∧
    (screen true true true (receipts 800 0 100 0) (costs 10 5 30 20)
      (receipts 800 0 100 60) (costs 60 5 30 20) 60 50 80000 10000).2.2 = true := by
  decide

end Obstruction
