import Commonwealth.Institutions

namespace Commonwealth.Statutory
open Commonwealth.Authority

inductive Survival where
  | preserved | unresolved | discharged
  deriving DecidableEq, Repr

structure Work where
  original : Nat
  proposed : Nat
  owner : Nat
  due : Nat
  usefulUntil : Nat
  survival : Survival
  scope : Nat

def follows (w : Work) : Bool := decide (w.survival ≠ .discharged)

/-- Scope encodes the complete actor, act, matter and revision. -/
def timely (w : Work) (ms : List Mandate) (slot : Nat) : Bool :=
  decide (w.survival = .preserved ∧ slot ≤ min w.due w.usefulUntil ∧
    (ms.filter fun m => active (some m) w.scope slot false).length = 1)

theorem locator_independent (w : Work) (next : Nat) (ms : List Mandate) (slot : Nat) :
    timely {w with proposed := next} ms slot = timely w ms slot := rfl

theorem no_power_at_revocation (w : Work) (m : Mandate) (slot : Nat)
    (h : w.survival = .preserved) (cut : m.revokedAt = some slot) :
    follows w = true ∧ timely w [m] slot = false := by
  simp [follows, timely, h, active, cut]

theorem unresolved_stays_open (w : Work) (ms : List Mandate) (slot : Nat)
    (h : w.survival = .unresolved) :
    follows w = true ∧ timely w ms slot = false := by
  simp [follows, timely, h]

theorem too_late_for_opportunity (w : Work) (ms : List Mandate) (slot : Nat)
    (late : w.usefulUntil < slot) : timely w ms slot = false := by
  have h : ¬ slot ≤ min w.due w.usefulUntil := by omega
  simp [timely, h]

theorem different_act (w : Work) (m : Mandate) (slot : Nat) (h : m.scope ≠ w.scope) :
    timely w [m] slot = false := by
  have ne : (m.scope == w.scope) = false := by simp [h]
  simp [timely, active, ne]

theorem overlap (w : Work) (a b : Mandate) (slot : Nat)
    (ha : active (some a) w.scope slot false = true)
    (hb : active (some b) w.scope slot false = true) :
    timely w [a,b] slot = false := by simp [timely, ha, hb]

def complete (children wanted : List Nat) : Bool :=
  !wanted.isEmpty && wanted.all fun n => children.count n == 1

theorem range_witness :
    complete (List.range' 1 9) [10,11,12] = false ∧
    complete (List.range' 1 15) [10,11,12] = true ∧
    complete [10,12] [10,11,12] = false := by decide

theorem ordinary_threshold (present yes : Nat) :
    (2 * present + 2) / 3 ≤ yes ↔ 2 * present ≤ 3 * yes := by omega

theorem required_threshold (present yes : Nat) :
    present / 2 + 1 ≤ yes ↔ present < 2 * yes := by omega

end Commonwealth.Statutory
