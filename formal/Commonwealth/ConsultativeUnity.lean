import Std

set_option autoImplicit false
namespace ConsultativeUnity

/-- Only an affirmative, independently checked fact counts. Unknown is not cleared. -/
def checked (x : Option Bool) : Bool := x == some true

structure Decision where
  scope : Nat
  revision : Nat
  reviewedScope : Nat
  reviewedRevision : Nat
  now : Nat
  expires : Nat
  evidenceWarrant : Option Bool
  mandate : Option Bool
  independentReview : Option Bool
  dissentPreserved : Option Bool
  refusalProtected : Option Bool
  owedAccessProtected : Option Bool
  reviewRoute : Option Bool
  materialChallengeResolved : Option Bool
  unanimous : Bool
  confident : Bool
  deriving Repr

/-- Read-only eligibility screen for a bounded, ordinary cooperative act.
    It neither establishes the premises nor grants authority. -/
def ready (d : Decision) : Bool :=
  decide (0 < d.scope) && decide (0 < d.revision) &&
  d.scope == d.reviewedScope && d.revision == d.reviewedRevision &&
  decide (d.now < d.expires) &&
  checked d.evidenceWarrant && checked d.mandate &&
  checked d.independentReview && checked d.dissentPreserved &&
  checked d.refusalProtected && checked d.owedAccessProtected &&
  checked d.reviewRoute && checked d.materialChallengeResolved

theorem voteNotWarrant (d : Decision) (v c : Bool) :
    ready {d with unanimous := v, confident := c} = ready d := rfl

theorem noEvidence (d : Decision) (h : d.evidenceWarrant ≠ some true) :
    ready d = false := by simp [ready, checked, h]

theorem staleReview (d : Decision) (h : d.revision ≠ d.reviewedRevision) :
    ready d = false := by simp [ready, h]

theorem wrongScope (d : Decision) (h : d.scope ≠ d.reviewedScope) :
    ready d = false := by simp [ready, h]

theorem expiry (d : Decision) (h : ¬ d.now < d.expires) :
    ready d = false := by simp [ready, h]

theorem lostDissent (d : Decision) (h : d.dissentPreserved ≠ some true) :
    ready d = false := by simp [ready, checked, h]

theorem coercedRefusal (d : Decision) (h : d.refusalProtected ≠ some true) :
    ready d = false := by simp [ready, checked, h]

theorem lostAccess (d : Decision) (h : d.owedAccessProtected ≠ some true) :
    ready d = false := by simp [ready, checked, h]

theorem unresolvedChallenge (d : Decision) (h : d.materialChallengeResolved ≠ some true) :
    ready d = false := by simp [ready, checked, h]

theorem noIndependentReview (d : Decision) (h : d.independentReview ≠ some true) :
    ready d = false := by simp [ready, checked, h]

structure Outcome where
  scope : Nat
  revision : Nat
  observedScope : Nat
  observedRevision : Nat
  independentObservation : Option Bool
  intendedEffect : Option Bool
  repairComplete : Option Bool
  materialChallengeResolved : Option Bool
  forgiven : Bool
  deriving Repr

/-- Outcome closure is a distinct judgment; forgiveness never clears an outstanding debt. -/
def closed (o : Outcome) : Bool :=
  decide (0 < o.scope) && decide (0 < o.revision) &&
  o.scope == o.observedScope && o.revision == o.observedRevision &&
  checked o.independentObservation && checked o.intendedEffect &&
  checked o.repairComplete && checked o.materialChallengeResolved

theorem forgivenessNotRepair (o : Outcome) (v : Bool) :
    closed {o with forgiven := v} = closed o := rfl

theorem missingEffect (o : Outcome) (h : o.intendedEffect ≠ some true) :
    closed o = false := by simp [closed, checked, h]

theorem debtOpen (o : Outcome) (h : o.repairComplete ≠ some true) :
    closed o = false := by simp [closed, checked, h]

theorem staleOutcome (o : Outcome) (h : o.revision ≠ o.observedRevision) :
    closed o = false := by simp [closed, h]

theorem challengeKeepsOpen (o : Outcome) (h : o.materialChallengeResolved ≠ some true) :
    closed o = false := by simp [closed, checked, h]

def good : Decision := ⟨1, 2, 1, 2, 3, 4, some true, some true, some true,
  some true, some true, some true, some true, some true, false, false⟩
def observed : Outcome := ⟨1, 2, 1, 2, some true, some true, some true, some true, false⟩

example : ready good = true := by decide
example : ready {good with unanimous := true, evidenceWarrant := none} = false := by decide
example : ready {good with confident := true, dissentPreserved := some false} = false := by decide
example : ready {good with refusalProtected := none} = false := by decide
example : ready {good with independentReview := some false} = false := by decide
example : ready {good with reviewedRevision := 1} = false := by decide
example : ready {good with now := 4} = false := by decide
example : closed observed = true := by decide
example : closed {observed with forgiven := true, repairComplete := some false} = false := by decide
example : closed {observed with intendedEffect := none} = false := by decide
example : closed {observed with observedScope := 2} = false := by decide
example : closed {observed with observedRevision := 1} = false := by decide

#print axioms voteNotWarrant
#print axioms noEvidence
#print axioms staleReview
#print axioms wrongScope
#print axioms expiry
#print axioms lostDissent
#print axioms coercedRefusal
#print axioms lostAccess
#print axioms unresolvedChallenge
#print axioms noIndependentReview
#print axioms forgivenessNotRepair
#print axioms missingEffect
#print axioms debtOpen
#print axioms staleOutcome
#print axioms challengeKeepsOpen
end ConsultativeUnity
