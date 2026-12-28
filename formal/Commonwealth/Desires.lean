namespace Desires

/-- Additional vetoes on an otherwise authorized proposal. -/
def renewal (prior independent reported actual : Bool) : Bool :=
  prior && independent && reported && actual

def assent (prior steered disclosed alternatives safeExit : Bool)
    (lastInfluence confirmed minimumWait : Nat) : Bool :=
  prior && disclosed && alternatives && safeExit &&
    (!steered || decide (lastInfluence + minimumWait < confirmed))

def purpose (prior current : Bool) (chosen proposed : Nat) : Bool :=
  prior && current && decide (chosen = proposed)

def timeShare (prior freelyAgreed : Bool) (beforeTime afterTime floorTime : Nat) : Bool :=
  prior && decide (floorTime ≤ afterTime) &&
    (decide (beforeTime ≤ afterTime) || freelyAgreed)

def care (prior safeguarded remedy : Bool) (reach capacity : Nat) : Bool :=
  prior && safeguarded && remedy && decide (reach ≤ capacity)

theorem finished (p i r : Bool) : renewal p i r false = false := by
  simp [renewal]

theorem selfReview (p r a : Bool) : renewal p false r a = false := by
  simp [renewal]

theorem tooEarly (p d a s : Bool) (t c w : Nat) (h : c ≤ t + w) :
    assent p true d a s t c w = false := by
  simp [assent, Nat.not_lt_of_ge h]

theorem noSubstitution (p c : Bool) (x y : Nat) (h : x ≠ y) :
    purpose p c x y = false := by
  simp [purpose, h]

theorem noForcedLoss (p : Bool) (x y f : Nat) (h : y < x) :
    timeShare p false x y f = false := by
  have lost : ¬ x ≤ y := by omega
  simp [timeShare, lost]

theorem floorProtected (p a : Bool) (x y f : Nat) (h : y < f) :
    timeShare p a x y f = false := by
  have lost : ¬ f ≤ y := by omega
  simp [timeShare, lost]

theorem insufficientCare (p a r : Bool) (x y : Nat) (h : y < x) :
    care p a r x y = false := by
  have lost : ¬ x ≤ y := by omega
  simp [care, lost]

theorem greaterReach (p a r : Bool) (x y z : Nat) (h : x ≤ y)
    (ok : care p a r y z = true) : care p a r x z = true := by
  simp only [care, Bool.and_eq_true, decide_eq_true_eq] at ok ⊢
  exact ⟨ok.1, Nat.le_trans h ok.2⟩

def allPass (a b c d e : Bool) : Bool := a && b && c && d && e

theorem noCompensation (a b c d e : Bool) (h : allPass a b c d e = true) :
    a = true ∧ b = true ∧ c = true ∧ d = true ∧ e = true := by
  simp only [allPass, Bool.and_eq_true] at h
  exact ⟨h.1.1.1.1, h.1.1.1.2, h.1.1.2, h.1.2, h.2⟩

example : allPass (renewal true true true true)
    (assent true true true true true 2 5 2)
    (purpose true true 4 4) (timeShare true true 8 7 6)
    (care true true true 3 3) = true := by decide

end Desires

namespace Desires

/-- The office may rely on this particular assent only. A false result
    authorizes no substitute decision and never suspends a refusal. -/
def reliance (yes prior routes outside matched answered timely disclosed alternatives safeExit : Bool)
    (last confirmed wait : Nat) : Bool :=
  yes && routes && outside && matched && answered && timely &&
    assent prior (decide (0 < last)) disclosed alternatives safeExit last confirmed wait

theorem refusalStands (p r o m a t d b s : Bool) (l c w : Nat) :
    reliance false p r o m a t d b s l c w = false := by simp [reliance]

theorem routeRequired (y p o m a t d b s : Bool) (l c w : Nat) :
    reliance y p false o m a t d b s l c w = false := by simp [reliance]

theorem noSelfAudit (y p r m a t d b s : Bool) (l c w : Nat) :
    reliance y p r false m a t d b s l c w = false := by simp [reliance]

theorem omittedReceipt (y p r o a t d b s : Bool) (l c w : Nat) :
    reliance y p r o false a t d b s l c w = false := by simp [reliance]

theorem unresolved (y p r o m t d b s : Bool) (l c w : Nat) :
    reliance y p r o m false t d b s l c w = false := by simp [reliance]

theorem lateReply (y p r o m a d b s : Bool) (l c w : Nat) :
    reliance y p r o m a false d b s l c w = false := by simp [reliance]

theorem newPressure (y p r o m a t d b s : Bool) (l c w : Nat)
    (pos : 0 < l) (early : c ≤ l + w) :
    reliance y p r o m a t d b s l c w = false := by
  simp [reliance, pos, tooEarly p d b s l c w early]

/-- Every affected person must have a usable route, including people who
    do not appear on the office's own list. -/
def Covered (affected usable : Nat → Prop) : Prop := ∀ i, affected i → usable i

theorem missingRoute {affected usable : Nat → Prop} {i : Nat}
    (present : affected i) (blocked : ¬ usable i) : ¬ Covered affected usable :=
  fun h => blocked (h i present)

def Apart (first second : Nat → Prop) : Prop := ∀ i, first i → ¬ second i

theorem commonController {first second : Nat → Prop} {i : Nat}
    (x : first i) (y : second i) : ¬ Apart first second := fun h => h i x y

/-- A projection cannot distinguish histories whose observable records coincide. -/
theorem unseen {World Evidence : Type} (observe : World → Evidence)
    (rule : Evidence → Bool) (x y : World) (h : observe x = observe y) :
    rule (observe x) = rule (observe y) := congrArg rule h

example : reliance true true true true true true true true true true 5 8 2 = true := by decide

end Desires

namespace EpistemicReview

/-- Minimum conditions for institutional reliance on a *specific* assessed claim.
    Missing or contradicted evidence is a hold, not a finding of falsity. -/
def claimReady (prior provenance examined symmetry discernment correction unresolved : Bool) : Bool :=
  prior && provenance && examined && symmetry && discernment && correction && !unresolved

/-- A positive claim audit is neither consent nor a warrant to continue power.
    These are supplementary review flags, not independent authorizations. -/
def reliance (claim assent necessity : Bool) : Bool × Bool :=
  (claim && assent, claim && assent && necessity)

theorem missingProvenance (p e s d c u : Bool) :
    claimReady p false e s d c u = false := by simp [claimReady]

theorem sponsorDoubleStandard (p v e d c u : Bool) :
    claimReady p v e false d c u = false := by
  cases p <;> cases v <;> cases e <;> simp [claimReady]

theorem distrustIsNotDiscernment (p v e s c u : Bool) :
    claimReady p v e s false c u = false := by
  cases p <;> cases v <;> cases e <;> cases s <;> simp [claimReady]

theorem unresolvedBlocks (p v e s d c : Bool) :
    claimReady p v e s d c true = false := by
  simp [claimReady]

theorem noConsentFromReview (c n : Bool) :
    reliance c false n = (false, false) := by simp [reliance]

theorem noRenewalWithoutNecessity (c a : Bool) :
    (reliance c a false).2 = false := by simp [reliance]

theorem unchangedRecord {World Evidence : Type} (observe : World → Evidence)
    (assessment : Evidence → Bool) (x y : World) (same : observe x = observe y) :
    assessment (observe x) = assessment (observe y) := congrArg assessment same

example : claimReady true true true true true true false = true := by decide
example : reliance true true false = (true, false) := by decide
example : reliance false true true = (false, false) := by decide

#print axioms missingProvenance
#print axioms sponsorDoubleStandard
#print axioms distrustIsNotDiscernment
#print axioms unresolvedBlocks
#print axioms noConsentFromReview
#print axioms noRenewalWithoutNecessity
#print axioms unchangedRecord

end EpistemicReview
