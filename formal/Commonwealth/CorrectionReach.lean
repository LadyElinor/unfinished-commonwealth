import Std

set_option autoImplicit false
namespace CorrectionReach
/-- Edges have already been verified as material reliance, not mere citations. -/
inductive Affected {α : Type} (depends : α → α → Prop) (root : α) : α → Prop where
  | root : Affected depends root root
  | next {a b : α} : Affected depends root a → depends a b → Affected depends root b

inductive Disposition where
  | pending | upheldOnOtherEvidence | revised | withdrawn
  deriving DecidableEq

structure Receipt where
  expectedRevision : Nat
  receivedRevision : Nat
  notified : Option Bool
  independentReview : Option Bool
  disposition : Disposition
  outcomeObserved : Option Bool
  unresolvedObjection : Bool
  deriving DecidableEq

def closed (r : Receipt) : Prop :=
  r.expectedRevision = r.receivedRevision ∧ r.notified = some true ∧
  r.independentReview = some true ∧ r.disposition ≠ .pending ∧
  r.outcomeObserved = some true ∧ r.unresolvedObjection = false

def Complete {α : Type} (depends : α → α → Prop) (root : α) (receipts : α → Receipt) : Prop :=
  ∀ a, Affected depends root a → closed (receipts a)

theorem propagation {α : Type} {depends : α → α → Prop} {root a b : α}
    {receipts : α → Receipt} (h : Complete depends root receipts)
    (p : Affected depends root a) (e : depends a b) : closed (receipts b) :=
  h b (.next p e)

theorem stale_revision_blocks (r : Receipt) (h : r.expectedRevision ≠ r.receivedRevision) :
    ¬ closed r := fun c => h c.1

theorem missing_delivery_blocks (r : Receipt) (h : r.outcomeObserved = none) :
    ¬ closed r := by
  intro c
  have z := c.2.2.2.2.1
  rw [h] at z
  contradiction

theorem interested_review_blocks (r : Receipt) (h : r.independentReview = some false) :
    ¬ closed r := by
  intro c
  have z := c.2.2.1
  rw [h] at z
  contradiction

theorem open_objection_blocks (r : Receipt) (h : r.unresolvedObjection = true) :
    ¬ closed r := by
  intro c
  have z := c.2.2.2.2.2
  rw [h] at z
  contradiction

/-- A renamed service does not prove functional continuity or reform. -/
structure Reform where
  functionMapped : Option Bool
  replacementUsable : Option Bool
  independentFollowup : Option Bool
  protectedDissent : Option Bool
  observedOutcome : Option Bool
  deriving DecidableEq

def held (r : Reform) : Prop :=
  r.functionMapped = some true ∧ r.replacementUsable = some true ∧
  r.independentFollowup = some true ∧ r.protectedDissent = some true ∧
  r.observedOutcome = some true

theorem unknown_replacement_blocks (r : Reform) (h : r.replacementUsable = none) :
    ¬ held r := by
  intro c
  have z := c.2.1
  rw [h] at z
  contradiction

theorem suppressed_dissent_blocks (r : Reform) (h : r.protectedDissent = some false) :
    ¬ held r := by
  intro c
  have z := c.2.2.2.1
  rw [h] at z
  contradiction

def receipt : Receipt := ⟨2,2,some true,some true,.upheldOnOtherEvidence,some true,false⟩
example : closed receipt := by unfold closed; decide
example : ¬ closed {receipt with disposition := .pending} := by unfold closed; decide
example : ¬ closed {receipt with receivedRevision := 1} := by unfold closed; decide
example : ¬ held ⟨some true,some true,none,some true,some true⟩ := by unfold held; decide
example : held ⟨some true,some true,some true,some true,some true⟩ := by unfold held; decide

#print axioms propagation
#print axioms stale_revision_blocks
#print axioms missing_delivery_blocks
#print axioms interested_review_blocks
#print axioms open_objection_blocks
#print axioms unknown_replacement_blocks
#print axioms suppressed_dissent_blocks
end CorrectionReach
