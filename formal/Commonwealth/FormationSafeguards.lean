import Commonwealth.Formation
import Commonwealth.IndependentSafeguards

namespace Commonwealth.FormationSafeguards
open Commonwealth.Formation
open IndependentSafeguards

/-- Each Boolean intake verdict represents a scope-checked, anchor-checked
    projection of the corresponding protected review, not an authorization. -/
structure Intake where
  coercion : Bool
  capture : Bool
  publicClaim : Bool
  dependentCost : Bool
  costPlanComplete : Bool
  deriving Repr

def eligible (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (i : Intake) : Bool :=
  Formation.eligible p c m s r && i.coercion && i.capture &&
  (p.publicReliance != some true || i.publicClaim) &&
  (p.kind != .sacrifice || (i.dependentCost && i.costPlanComplete))

theorem no_new_authority (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (i : Intake)
    (h : eligible p c m s r i = true) : Formation.eligible p c m s r = true := by
  simp only [eligible, Bool.and_eq_true] at h
  exact h.1.1.1.1

theorem requires_protected_consent (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (i : Intake)
    (h : i.coercion = false) : eligible p c m s r i = false := by simp [eligible, h]

theorem requires_independent_review (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (i : Intake)
    (h : i.capture = false) : eligible p c m s r i = false := by simp [eligible, h]

theorem public_claim_requires_protected_intake (p : Proposal) (c : Option Consent)
    (m : Option Mandate) (s : Option Safeguards) (r : Option ClaimReview) (i : Intake)
    (h : p.publicReliance = some true) (q : i.publicClaim = false) :
    eligible p c m s r i = false := by simp [eligible, h, q]

theorem sacrifice_requires_costs (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (i : Intake)
    (h : p.kind = .sacrifice) (q : i.costPlanComplete = false) :
    eligible p c m s r i = false := by simp [eligible, h, q]

def dutyStatus (d : Duty) (r : Option Receipt) (intake delivery : Bool) : DutyStatus :=
  match Formation.dutyStatus d r with
  | .settled => if intake && delivery then .settled else .open
  | other => other

theorem no_settlement_without_intake (d : Duty) (r : Option Receipt) (delivery : Bool)
    : dutyStatus d r false delivery ≠ .settled := by
  unfold dutyStatus
  cases Formation.dutyStatus d r <;> simp

theorem no_settlement_without_delivery (d : Duty) (r : Option Receipt) (intake : Bool)
    : dutyStatus d r intake false ≠ .settled := by
  unfold dutyStatus
  cases Formation.dutyStatus d r <;> simp

theorem existing_duty_not_erased (d : Duty) (r : Option Receipt) (intake delivery : Bool)
    (h : Formation.dutyStatus d r = .open) : dutyStatus d r intake delivery = .open := by
  simp [dutyStatus, h]

end Commonwealth.FormationSafeguards
