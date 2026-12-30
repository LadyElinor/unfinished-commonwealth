import Commonwealth.DurableDelivery
set_option autoImplicit false

namespace OutcomeReview
open DurableDelivery

/-- A review is scoped to one obligation and one evidence revision.
    The service or substitute must actually reach the person. -/
structure Review where
  key : Nat
  revision : Nat
  traceable : Bool
  independent : Bool
  standing : Bool
  received : Bool
  disputed : Bool
  harmOpen : Bool
  reported : Bool

def pending (p : Phase) (key revision : Nat) (r : Review) : Bool :=
  outstanding p || r.key != key || r.revision != revision || !r.traceable ||
  !r.independent || !r.standing || !r.received || r.disputed || r.harmOpen

theorem report_irrelevant (p : Phase) (k n : Nat) (r : Review) (b : Bool) :
    pending p k n { r with reported := b } = pending p k n r := rfl

theorem closure_requires (p : Phase) (k n : Nat) (r : Review)
    (h : pending p k n r = false) :
    (p = .delivered ∨ p = .repaired) ∧ r.key = k ∧ r.revision = n ∧
    r.traceable = true ∧ r.independent = true ∧ r.standing = true ∧
    r.received = true ∧ r.disputed = false ∧ r.harmOpen = false := by
  cases p <;> simp [pending, outstanding, and_assoc] at h ⊢ <;> exact h

theorem subsequent_evidence (p q : Phase) (k n : Nat) (r : Review)
    (h : pending p k n r = false) :
    pending q k (n+1) {r with disputed := false} = true := by
  have old := (closure_requires p k n r h).2.2.1
  simp [pending, old]

theorem late_conflict (k n : Nat) (r : Review) :
    pending (observe .delivered .fence true) k n r = true := by
  simp [pending, observe, outstanding]

theorem unremedied (p : Phase) (k n : Nat) (r : Review) (h : r.harmOpen = true) :
    pending p k n {r with received := true} = true := by
  simp [pending, h]

example : pending .repaired 4 2 ⟨4,2,true,true,true,true,false,false,false⟩ = false := rfl
end OutcomeReview
