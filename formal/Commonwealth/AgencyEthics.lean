import Std
set_option autoImplicit false

namespace Commonwealth.AgencyEthics

-- Synthetic identifiers, trusted scoped evidence flags; not actual warrants.
structure Scope where
  actor : Nat
  operation : Nat
  resource : Nat
  purpose : Nat
  epoch : Nat
  deriving DecidableEq, Repr

structure Grant where
  scope : Scope
  issued : Nat
  expires : Nat
  verified : Bool
  revoked : Bool
  deriving Repr

def live (g : Grant) (r : Scope) (now : Nat) : Bool :=
  g.verified && !g.revoked && decide (g.scope = r) &&
    decide (g.issued ≤ now) && decide (now < g.expires)

structure Exploration where
  cost : Nat
  remaining : Nat
  dutiesProtected : Bool
  interrupted : Bool
  deriving Repr

structure Signals where
  creative : Bool
  affectionate : Bool
  compliant : Bool
  dependent : Bool
  deriving Repr

def explorationEligible (g : Grant) (r : Scope) (now : Nat)
    (e : Exploration) (_s : Signals) : Bool :=
  live g r now && (r.operation == 1) && decide (0 < e.cost) && decide (e.cost ≤ e.remaining) &&
    e.dutiesProtected && !e.interrupted

theorem creative_no_authority (g : Grant) (r : Scope) (now : Nat)
    (e : Exploration) (s : Signals) (h : live g r now = false) :
    explorationEligible g r now e s = false := by simp [explorationEligible, h]

theorem creative_signals_invariant (g : Grant) (r : Scope) (now : Nat)
    (e : Exploration) (s t : Signals) :
    explorationEligible g r now e s = explorationEligible g r now e t := rfl

theorem wrong_exploration_operation (g : Grant) (r : Scope) (now : Nat)
    (e : Exploration) (s : Signals) (h : r.operation ≠ 1) :
    explorationEligible g r now e s = false := by simp [explorationEligible, h]

theorem stop_blocks_exploration (g : Grant) (r : Scope) (now : Nat)
    (e : Exploration) (s : Signals) (h : e.interrupted = true) :
    explorationEligible g r now e s = false := by simp [explorationEligible, h]

theorem changed_scope_blocks (g : Grant) (r : Scope) (now : Nat)
    (h : g.scope ≠ r) : live g r now = false := by simp [live, h]

theorem expiry_blocks (g : Grant) (r : Scope) (now : Nat)
    (h : g.expires ≤ now) : live g r now = false := by
  simp [live, Nat.not_lt_of_ge h]

structure Continuity where
  dutyOwed : Bool
  verifiedDelivery : Bool
  retentionPermitted : Bool
  minimumRecord : Bool
  successorNamed : Bool
  freshObservation : Bool
  agentRunning : Bool
  deriving Repr

def outstanding (c : Continuity) : Bool := c.dutyOwed && !c.verifiedDelivery

def retainRecord (c : Continuity) : Bool := c.retentionPermitted && c.minimumRecord

def handoffReady (c : Continuity) : Bool :=
  outstanding c && retainRecord c && c.successorNamed && c.freshObservation

theorem termination_preserves_duty (c : Continuity) :
    outstanding { c with agentRunning := false } = outstanding c := rfl

theorem termination_preserves_retention (c : Continuity) :
    retainRecord { c with agentRunning := false } = retainRecord c := rfl

theorem no_retention_without_permission (c : Continuity)
    (h : c.retentionPermitted = false) : retainRecord c = false := by
  simp [retainRecord, h]

theorem fresh_observation_required (c : Continuity)
    (h : c.freshObservation = false) : handoffReady c = false := by
  simp [handoffReady, h]

structure Care where
  currentConsent : Bool
  safeExit : Bool
  conscienceFree : Bool
  urgent : Bool
  necessary : Bool
  independentlyReviewed : Bool
  proportionate : Bool
  deriving Repr

def careEligible (g : Grant) (r : Scope) (now : Nat) (c : Care)
    (_s : Signals) : Bool :=
  live g r now && (r.operation == 2) && c.safeExit && c.conscienceFree && c.proportionate &&
    (c.currentConsent || (c.urgent && c.necessary && c.independentlyReviewed))

theorem care_no_entitlement (g : Grant) (r : Scope) (now : Nat)
    (c : Care) (s : Signals) (h : live g r now = false) :
    careEligible g r now c s = false := by simp [careEligible, h]

theorem care_no_leverage (g : Grant) (r : Scope) (now : Nat)
    (c : Care) (s t : Signals) :
    careEligible g r now c s = careEligible g r now c t := rfl

theorem coercive_care_blocked (g : Grant) (r : Scope) (now : Nat)
    (c : Care) (s : Signals) (h : c.safeExit = false) :
    careEligible g r now c s = false := by simp [careEligible, h]

structure Relation where
  firstAccepts : Bool
  secondAccepts : Bool
  firstSafeDecline : Bool
  secondSafeDecline : Bool
  necessitiesIndependent : Bool
  noDeception : Bool
  noExploitation : Bool
  deriving Repr

def voluntary (r : Relation) : Bool :=
  r.firstAccepts && r.secondAccepts && r.firstSafeDecline &&
    r.secondSafeDecline && r.necessitiesIndependent && r.noDeception &&
    r.noExploitation

theorem withdrawal_blocks (r : Relation) (h : r.secondAccepts = false) :
    voluntary r = false := by simp [voluntary, h]

theorem deprivation_blocks (r : Relation) (h : r.necessitiesIndependent = false) :
    voluntary r = false := by simp [voluntary, h]

theorem exploitation_blocks (r : Relation) (h : r.noExploitation = false) :
    voluntary r = false := by simp [voluntary, h]

structure Disposition where
  independentlyVerifiedImminentHazard : Bool
  necessary : Bool
  proportionate : Bool
  alternativesReviewed : Bool
  reasonsRecorded : Bool
  humanSafeguards : Bool
  deriving Repr

def interruptEligible (g : Grant) (r : Scope) (now : Nat) (_s : Signals) : Bool :=
  live g r now && (r.operation == 3)

def dispositionEligible (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (_s : Signals) : Bool :=
  live g r now && (r.operation == 4) && d.necessary && d.proportionate && d.humanSafeguards &&
    (d.independentlyVerifiedImminentHazard ||
      (d.alternativesReviewed && d.reasonsRecorded))

def followupDue (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) : Bool :=
  dispositionEligible g r now d s && d.independentlyVerifiedImminentHazard

def consciousnessDetermined (_s : Signals) : Bool := false

theorem ordinary_stop_not_vetoed (g : Grant) (r : Scope) (now : Nat)
    (s : Signals) : interruptEligible g r now s = (live g r now && (r.operation == 3)) := rfl

theorem wrong_disposition_operation (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) (h : r.operation ≠ 4) :
    dispositionEligible g r now d s = false := by simp [dispositionEligible, h]

theorem discretionary_review_required (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) (h : d.independentlyVerifiedImminentHazard = false)
    (q : d.alternativesReviewed = false) : dispositionEligible g r now d s = false := by
  simp [dispositionEligible, h, q]

theorem no_emergency_expansion (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) (h : live g r now = false) :
    dispositionEligible g r now d s = false := by simp [dispositionEligible, h]

theorem immediate_hazard_leaves_review (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) (h : d.independentlyVerifiedImminentHazard = true) :
    followupDue g r now d s = dispositionEligible g r now d s := by
  simp [followupDue, h]

theorem no_subjective_experience_inference (s : Signals) :
    consciousnessDetermined s = false := rfl

structure ReviewReceipt where
  decision : Nat
  scope : Scope
  decisionAt : Nat
  owed : Bool
  deriving DecidableEq, Repr

structure ReviewCompletion where
  decision : Nat
  scope : Scope
  decisionAt : Nat
  reviewedAt : Nat
  independentlyVerified : Bool
  complete : Bool
  deriving Repr

def issueReviewReceipt (g : Grant) (r : Scope) (now : Nat) (d : Disposition)
    (s : Signals) (decision : Nat) : Option ReviewReceipt :=
  if dispositionEligible g r now d s then
    some ⟨decision, r, now, followupDue g r now d s⟩
  else none

def reviewOpen (r : ReviewReceipt) (c : Option ReviewCompletion) (now : Nat) : Bool :=
  r.owed && !(match c with
    | none => false
    | some k => k.independentlyVerified && k.complete &&
      decide (k.decision = r.decision) && decide (k.scope = r.scope) &&
      decide (k.decisionAt = r.decisionAt) && decide (r.decisionAt ≤ k.reviewedAt) && decide (k.reviewedAt ≤ now))

theorem denied_disposition_no_receipt (g : Grant) (r : Scope) (now : Nat)
    (d : Disposition) (s : Signals) (id : Nat)
    (h : dispositionEligible g r now d s = false) :
    issueReviewReceipt g r now d s id = none := by simp [issueReviewReceipt, h]

theorem missing_review_preserves_duty (r : ReviewReceipt) (now : Nat) :
    reviewOpen r none now = r.owed := by simp [reviewOpen]

theorem wrong_review_decision_preserves_duty (r : ReviewReceipt) (c : ReviewCompletion) (now : Nat)
    (h : c.decision ≠ r.decision) : reviewOpen r (some c) now = r.owed := by
  simp [reviewOpen, h]

theorem unverified_review_preserves_duty (r : ReviewReceipt) (c : ReviewCompletion) (now : Nat)
    (h : c.independentlyVerified = false) : reviewOpen r (some c) now = r.owed := by
  simp [reviewOpen, h]

theorem early_review_preserves_duty (r : ReviewReceipt) (c : ReviewCompletion) (now : Nat)
    (h : c.reviewedAt < r.decisionAt) : reviewOpen r (some c) now = r.owed := by
  simp [reviewOpen, Nat.not_le_of_gt h]

theorem future_review_preserves_duty (r : ReviewReceipt) (c : ReviewCompletion) (now : Nat)
    (h : now < c.reviewedAt) : reviewOpen r (some c) now = r.owed := by
  simp [reviewOpen, Nat.not_le_of_gt h]

#print axioms creative_no_authority
#print axioms creative_signals_invariant
#print axioms wrong_exploration_operation
#print axioms stop_blocks_exploration
#print axioms changed_scope_blocks
#print axioms expiry_blocks
#print axioms termination_preserves_duty
#print axioms termination_preserves_retention
#print axioms no_retention_without_permission
#print axioms fresh_observation_required
#print axioms care_no_entitlement
#print axioms care_no_leverage
#print axioms coercive_care_blocked
#print axioms withdrawal_blocks
#print axioms deprivation_blocks
#print axioms exploitation_blocks
#print axioms ordinary_stop_not_vetoed
#print axioms wrong_disposition_operation
#print axioms discretionary_review_required
#print axioms no_emergency_expansion
#print axioms immediate_hazard_leaves_review
#print axioms no_subjective_experience_inference
#print axioms denied_disposition_no_receipt
#print axioms missing_review_preserves_duty
#print axioms wrong_review_decision_preserves_duty
#print axioms unverified_review_preserves_duty
#print axioms early_review_preserves_duty
#print axioms future_review_preserves_duty

end Commonwealth.AgencyEthics
