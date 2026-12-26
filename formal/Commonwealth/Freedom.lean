import Commonwealth.Incidence

namespace Freedom

-- The four outputs are separate decisions about an established obligation.
def room (a b c d : Bool) := (a && d) || (b && c)

def transfer (accept ready incumbent : Bool) : Nat :=
  if accept && ready then 1 else if incumbent then 0 else 2

def invite (live same yes permit : Bool) (stock floor loss : Nat) :=
  live && same && yes && permit && decide (floor + loss ≤ stock)

def close (delivered independent conflict : Bool) (roots : Nat) :=
  delivered && independent && !conflict && decide (2 ≤ roots)

def schedule (a b c d : Bool) (before after relief : Nat) :=
  room a b c d && decide (after ≤ before) && decide (after < relief)

theorem echoes (p i c : Bool) (n : Nat) (few : n < 2) :
    close p i c n = false := by simp [close, Nat.not_le_of_lt few]

theorem unresolved (p i : Bool) (n : Nat) :
    close p i true n = false := by simp [close]

theorem noReceipt (i c : Bool) (n : Nat) :
    close false i c n = false := by simp [close]

theorem custody (v e i c : Bool) (d p h r b a s n : Nat) (gap : 0 < h + r) :
    close (Incidence.assess v e i d p h r b a s).2.1 i c n = false := by
  rw [Incidence.custodyOrDiversion v e i d p h r b a s gap]
  exact noReceipt i c n

theorem threshold (a b c d : Bool) (x y z : Nat) (high : z ≤ y) :
    schedule a b c d x y z = false := by simp [schedule, Nat.not_lt_of_ge high]

theorem costRise (a b c d : Bool) (x y z : Nat) (rise : x < y) :
    schedule a b c d x y z = false := by simp [schedule, Nat.not_le_of_lt rise]

theorem collision (x y z : Nat) :
    schedule true false true false x y z = false := by simp [schedule, room]

theorem feasible (a b c d : Bool) (x y z : Nat)
    (ok : schedule a b c d x y z = true) :
    (a = true ∧ d = true) ∨ (b = true ∧ c = true) := by
  simp [schedule, room] at ok
  exact ok.1.1

theorem shortfall (a b c d : Bool) (s f l : Nat) (gap : s < f + l) :
    invite a b c d s f l = false := by simp [invite, Nat.not_le_of_lt gap]

theorem wrongPurpose (a c d : Bool) (s f l : Nat) :
    invite a false c d s f l = false := by simp [invite]

theorem noAssent (a b d : Bool) (s f l : Nat) :
    invite a b false d s f l = false := by simp [invite]

theorem reserve (a b : Bool) (gap : a = false ∨ b = false) :
    transfer a b false = 2 ∧ transfer a b true = 0 := by
  rcases gap with h | h <;> simp [transfer,h]

theorem limitedSuccession (a c d : Bool) (s f l : Nat) :
    transfer true true false = 1 ∧ invite a false c d s f l = false :=
  ⟨rfl,wrongPurpose a c d s f l⟩

theorem reachable :
    close true true false 2 = true ∧ schedule true false false true 3 2 3 = true ∧
    invite true true true true 5 4 1 = true ∧ transfer true true true = 1 := by decide

end Freedom
