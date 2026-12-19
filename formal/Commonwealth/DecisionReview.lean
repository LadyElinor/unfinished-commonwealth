import Std
namespace Commonwealth.DecisionReview

/-- A handoff or a dispatch can never by itself close an open duty.
    The epoch distinguishes a reopened duty from the previous case. -/
inductive Event where
  | sent | handoff | verified (caseId epoch : Nat)
  deriving DecidableEq

def Open (id epoch : Nat) (journal : List Event) :=
  Event.verified id epoch ∉ journal

theorem handoff_preserves (id epoch : Nat) (xs : List Event) :
    Open id epoch (xs ++ [.sent, .handoff]) ↔ Open id epoch xs := by
  simp [Open]

theorem unrelated_receipt (id epoch other revision : Nat) (xs : List Event)
    (h : id ≠ other ∨ epoch ≠ revision) :
    Open id epoch (xs ++ [.verified other revision]) ↔ Open id epoch xs := by
  have ne : Event.verified id epoch ≠ Event.verified other revision := by
    intro eq
    cases eq
    simp at h
  simp [Open, ne]

theorem matching_receipt (id epoch : Nat) (xs : List Event) :
    ¬ Open id epoch (xs ++ [.verified id epoch]) := by simp [Open]

#print axioms handoff_preserves
#print axioms unrelated_receipt
#print axioms matching_receipt
end Commonwealth.DecisionReview
