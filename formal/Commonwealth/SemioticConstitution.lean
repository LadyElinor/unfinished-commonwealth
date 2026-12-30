import Commonwealth.OutcomeReview
set_option autoImplicit false

namespace Commonwealth.SemioticConstitution
open DurableDelivery OutcomeReview

/-- key and revision index a fixed person, event and promised outcome.
    Origin attribution, observation and verification are supplied facts. -/
inductive Kind where
  | promise | record | price | measure | receipt
  deriving DecidableEq

structure Item where
  key : Nat
  revision : Nat
  kind : Kind
  verified : Bool

def isReceipt (k n : Nat) (i : Item) : Bool :=
  i.key == k && i.revision == n && decide (i.kind = .receipt) && i.verified

def owed (p : Phase) (k n : Nat) (r : Review) (xs : List Item) : Bool :=
  pending p k n r || !(xs.any (isReceipt k n))

theorem add_sign (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (i : Item) (h : i.kind ≠ .receipt) :
    owed p k n r (i :: xs) = owed p k n r xs := by
  cases i with
  | mk a b kind verified =>
    cases kind <;> simp_all [owed, isReceipt]

theorem paper_only (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : ∀ i ∈ xs, i.kind ≠ .receipt) : owed p k n r xs = true := by
  induction xs with
  | nil => simp [owed]
  | cons i xs ih =>
    rw [add_sign p k n r xs i (h i (by simp))]
    exact ih (fun j hj => h j (List.mem_cons_of_mem _ hj))

theorem missing_repair (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : r.harmOpen = true) : owed p k n r xs = true := by
  simp [owed, pending, h]

theorem objection (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : r.disputed = true) : owed p k n r xs = true := by
  simp [owed, pending, h]

theorem later_revision (p q : Phase) (k n : Nat) (r : Review) (xs ys : List Item)
    (h : owed p k n r xs = false) : owed q k (n+1) {r with disputed := false} ys = true := by
  have old : pending p k n r = false := by
    cases he : pending p k n r <;> simp_all [owed]
  simp [owed, subsequent_evidence p q k n r old]

def clear : Review := ⟨1,2,true,true,true,true,false,false,true⟩
example : owed .delivered 1 2 clear [⟨1,2,.receipt,true⟩] = false := rfl
example : owed .delivered 1 2 clear [⟨1,1,.receipt,true⟩] = true := rfl
example : owed .delivered 1 2 clear [⟨2,2,.receipt,true⟩] = true := rfl
example : owed .reserved 1 2 clear [⟨1,2,.receipt,true⟩] = true := rfl

#print axioms paper_only
#print axioms missing_repair
#print axioms objection
#print axioms later_revision

/-- Positive attestations for one scoped review. Missing evidence maps to false. -/
structure Conditions where
  scope : Nat
  revision : Nat
  uncontested : Bool
  influencesDisclosed : Bool
  safeRefusal : Bool
  reflectionTime : Bool
  independentOutcome : Bool
  alternativesRestored : Bool
  unmetElsewhere : Bool
  protectedTime : Bool
  usableAlternatives : Bool
  safeReturn : Bool
  selfDirection : Bool

inductive Question where
  | formation | necessity | becoming

def basis (c : Conditions) : Question → Bool
  | .formation => c.influencesDisclosed && c.safeRefusal && c.reflectionTime
  | .necessity => c.independentOutcome && c.alternativesRestored && c.unmetElsewhere
  | .becoming => c.protectedTime && c.usableAlternatives && c.safeReturn && c.selfDirection

def supported (s r : Nat) (c : Conditions) (q : Question) : Bool :=
  (s == c.scope) && (r == c.revision) && c.uncontested && basis c q

theorem scoped_basis (s r : Nat) (c : Conditions) (q : Question) :
    supported s r c q = true ↔
    ((s = c.scope ∧ r = c.revision) ∧ c.uncontested = true) ∧ basis c q = true := by
  simp [supported, and_assoc]

theorem refusal_required (s r : Nat) (c : Conditions)
    (h : supported s r c .formation = true) : c.safeRefusal = true := by
  have b := ((scoped_basis s r c .formation).mp h).2
  simp [basis] at b
  exact b.1.2

theorem independent_comparison (s r : Nat) (c : Conditions)
    (h : supported s r c .necessity = true) :
    c.independentOutcome = true ∧ c.alternativesRestored = true ∧ c.unmetElsewhere = true := by
  simpa [basis, and_assoc] using ((scoped_basis s r c .necessity).mp h).2

theorem revision_conditions (s r : Nat) (c : Conditions)
    (h : supported s r c .becoming = true) :
    c.protectedTime = true ∧ c.usableAlternatives = true ∧
    c.safeReturn = true ∧ c.selfDirection = true := by
  simpa [basis, and_assoc] using ((scoped_basis s r c .becoming).mp h).2

#print axioms scoped_basis
#print axioms refusal_required
#print axioms independent_comparison
#print axioms revision_conditions

/-- XI. Custodian supplies scope, revision, question and time independently. -/
structure Reflection where
  scope : Nat
  revision : Nat
  question : Question
  checkedAt : Nat
  due : Nat
  sourcePreserved : Bool
  methodDisclosed : Bool
  inferenceExplained : Bool
  safeChallenge : Bool
  independentCheck : Bool
  correctionsVerified : Bool

deriving instance DecidableEq for Question

def reliance (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection) : Bool :=
  supported s r c q && decide (a.scope = s ∧ a.revision = r ∧ a.question = q) &&
  decide (a.checkedAt ≤ now ∧ now < a.due) &&
  a.sourcePreserved && a.methodDisclosed && a.inferenceExplained &&
  a.safeChallenge && a.independentCheck && a.correctionsVerified

theorem reliance_bounds (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection)
    (h : reliance s r now c q a = true) :
    supported s r c q = true ∧ a.scope = s ∧ a.revision = r ∧ a.question = q ∧
    a.checkedAt ≤ now ∧ now < a.due := by
  simp [reliance, and_assoc] at h
  exact ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2.1, h.2.2.2.2.2.1⟩

theorem expired (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection)
    (late : a.due ≤ now) : reliance s r now c q a = false := by
  simp [reliance, Nat.not_lt.mpr late]

theorem reopened (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection)
    (change : a.revision ≠ r) : reliance s r now c q a = false := by
  simp [reliance, change]

theorem challenged (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection)
    (openCase : c.uncontested = false) : reliance s r now c q a = false := by
  simp [reliance, supported, openCase]

theorem repair_required (s r now : Nat) (c : Conditions) (q : Question) (a : Reflection)
    (missing : a.correctionsVerified = false) : reliance s r now c q a = false := by
  simp [reliance, missing]

#print axioms reliance_bounds
#print axioms expired
#print axioms reopened
#print axioms challenged
#print axioms repair_required
end Commonwealth.SemioticConstitution
