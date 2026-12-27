import Std

set_option autoImplicit false
namespace RiskVerification

/-- Proof usability is an externally examined projection. A positive result
    is not permission to transact, disclose or change assistance. -/
def credentialUsable (current proof active limited clear independent noVeto : Bool) : Bool :=
  current && proof && active && limited && clear && independent && noVeto

theorem staleCredential (p a l c i v : Bool) :
    credentialUsable false p a l c i v = false := by simp [credentialUsable]

theorem formerRecipient (s p l c i v : Bool) :
    credentialUsable s p false l c i v = false := by simp [credentialUsable]

theorem unresolvedCredential (s p a l i v : Bool) :
    credentialUsable s p a l false i v = false := by simp [credentialUsable]

theorem noIncumbentVeto (s p a l c i : Bool) :
    credentialUsable s p a l c i false = false := by simp [credentialUsable]

structure Receipt where
  recipient : Nat
  scope : Nat
  revision : Nat
  active : Bool
  verified : Bool
  deriving DecidableEq

/-- A receipt's scope binds the exact subject, attribute and correction episode.
    False active means verified delinking, not destruction of required evidence. -/
def receiptKey (r : Receipt) : Nat × Nat × Nat × Bool :=
  (r.recipient, r.scope, r.revision, r.active)

def expectedKeys (scope revision : Nat) (roster : List (Nat × Bool)) :
    List (Nat × Nat × Nat × Bool) :=
  roster.map fun r => (r.1, scope, revision, r.2)

def correctionComplete (scope prior revision : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inventory independent clear : Bool) : Bool :=
  inventory && independent && clear && decide (prior < revision) &&
    decide ((roster.map Prod.fst).Nodup) && rs.all Receipt.verified &&
    decide ((expectedKeys scope revision roster).Perm (rs.map receiptKey))

theorem correctionNeedsInventory (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (i c : Bool) :
    correctionComplete s p v roster rs false i c = false := by
  simp [correctionComplete]

theorem correctionNeedsExaminer (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv c : Bool) :
    correctionComplete s p v roster rs inv false c = false := by
  simp [correctionComplete]

theorem correctionNeedsClearObjections (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv i : Bool) :
    correctionComplete s p v roster rs inv i false = false := by
  simp [correctionComplete]

theorem noSameRevision (scope v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv i c : Bool) :
    correctionComplete scope v v roster rs inv i c = false := by
  simp [correctionComplete]

theorem correctionExactKeys (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv i c : Bool)
    (h : correctionComplete s p v roster rs inv i c = true) :
    (expectedKeys s v roster).Perm (rs.map receiptKey) := by
  simp only [correctionComplete, Bool.and_eq_true, decide_eq_true_eq] at h
  exact h.2

theorem omittedRecipient (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv i c : Bool)
    (key : Nat × Nat × Nat × Bool)
    (required : key ∈ expectedKeys s v roster)
    (missing : key ∉ rs.map receiptKey) :
    correctionComplete s p v roster rs inv i c = false := by
  cases h : correctionComplete s p v roster rs inv i c with
  | false => rfl
  | true =>
    exact False.elim (missing ((correctionExactKeys s p v roster rs inv i c h).mem_iff.mp required))

theorem deliveryCount (s p v : Nat) (roster : List (Nat × Bool))
    (rs : List Receipt) (inv i c : Bool)
    (h : correctionComplete s p v roster rs inv i c = true) :
    roster.length = rs.length := by
  have eq := (correctionExactKeys s p v roster rs inv i c h).length_eq
  simpa [expectedKeys] using eq

/-- All amounts share the same unit and horizon. Scale is a common
    probability denominator; weighted losses are unrounded numerators. -/
def riskKernel (reviewed tailClear : Bool) (scale old new before after : Nat) : Bool :=
  reviewed && tailClear && decide (0 < scale) &&
    decide (new * scale + after < old * scale + before)

theorem tailCannotBeOffset (r : Bool) (s o n b a : Nat) :
    riskKernel r false s o n b a = false := by simp [riskKernel]

theorem reviewRequired (t : Bool) (s o n b a : Nat) :
    riskKernel false t s o n b a = false := by simp [riskKernel]

theorem zeroScale (r t : Bool) (o n b a : Nat) :
    riskKernel r t 0 o n b a = false := by simp [riskKernel]

theorem exportedRiskConsumesSaving (r t : Bool) (s o n b a : Nat)
    (h : o * s + b ≤ n * s + a) : riskKernel r t s o n b a = false := by
  simp [riskKernel, Nat.not_lt_of_ge h]

theorem exactSaving (s o n b a : Nat) (hs : 0 < s)
    (h : n * s + a < o * s + b) : riskKernel true true s o n b a = true := by
  simp [riskKernel, hs, h]

theorem increaseProposedLossCannotCreateCredit (r t : Bool) (s o n b a d : Nat)
    (h : riskKernel r t s o n b a = false) :
    riskKernel r t s o n b (a+d) = false := by
  by_cases hn : n * s + (a+d) < o * s + b
  · have ho : n * s + a < o * s + b := by omega
    simpa [riskKernel, hn, ho] using h
  · simp [riskKernel, hn]

structure Cell where
  recipient : Nat
  scenario : Nat
  weight : Nat
  before : Option Nat
  after : Option Nat
  ceiling : Option Nat
  deriving DecidableEq

abbrev Exposure := Nat × Nat × Nat

def exposure (c : Cell) : Exposure := (c.recipient, c.scenario, c.weight)

def rosterValid (scale : Nat) (roster : List Exposure) (cs : List Cell) : Bool :=
  decide (0 < scale ∧ roster ≠ []) &&
    decide ((roster.map fun r => (r.1, r.2.1)).Nodup) &&
    roster.all (fun r => decide (0 < r.2.2)) &&
    roster.all (fun r => decide (((roster.filter (fun q => q.1 == r.1)).map
      (fun q => q.2.2)).sum = scale)) &&
    decide (roster.Perm (cs.map exposure))

def known (c : Cell) : Bool :=
  c.before.isSome && c.after.isSome && c.ceiling.isSome

def bounded (c : Cell) : Bool :=
  match c.after, c.ceiling with
  | some a, some l => decide (a ≤ l)
  | _, _ => false

def riskAudit (reviewed : Bool) (scale old new : Nat) (roster : List Exposure)
    (cs : List Cell) : Bool :=
  rosterValid scale roster cs && cs.all known &&
    riskKernel reviewed (cs.all bounded) scale old new
      ((cs.map fun c => c.weight * c.before.getD 0).sum)
      ((cs.map fun c => c.weight * c.after.getD 0).sum)

theorem unknownCellBlocks (r : Bool) (s o n : Nat) (roster : List Exposure)
    (cs : List Cell) (c : Cell) (mem : c ∈ cs) (h : known c = false) :
    riskAudit r s o n roster cs = false := by
  cases ok : riskAudit r s o n roster cs with
  | false => rfl
  | true =>
    have allKnown : cs.all known = true := by
      simp only [riskAudit, Bool.and_eq_true] at ok
      exact ok.1.2
    have hk := List.all_eq_true.mp allKnown c mem
    rw [h] at hk
    cases hk

theorem exceededCellBlocks (r : Bool) (s o n : Nat) (roster : List Exposure)
    (cs : List Cell) (c : Cell) (mem : c ∈ cs) (h : bounded c = false) :
    riskAudit r s o n roster cs = false := by
  cases ok : riskAudit r s o n roster cs with
  | false => rfl
  | true =>
    have allBounded : cs.all bounded = true := by
      simp only [riskAudit, riskKernel, Bool.and_eq_true] at ok
      exact ok.2.1.1.2
    have hk := List.all_eq_true.mp allBounded c mem
    rw [h] at hk
    cases hk

theorem rosterRequired (r : Bool) (s o n : Nat) (roster : List Exposure)
    (cs : List Cell) (h : rosterValid s roster cs = false) :
    riskAudit r s o n roster cs = false := by simp [riskAudit, h]

#print axioms staleCredential
#print axioms formerRecipient
#print axioms unresolvedCredential
#print axioms noIncumbentVeto
#print axioms correctionNeedsInventory
#print axioms correctionNeedsExaminer
#print axioms correctionNeedsClearObjections
#print axioms noSameRevision
#print axioms correctionExactKeys
#print axioms omittedRecipient
#print axioms deliveryCount
#print axioms tailCannotBeOffset
#print axioms reviewRequired
#print axioms zeroScale
#print axioms exportedRiskConsumesSaving
#print axioms exactSaving
#print axioms increaseProposedLossCannotCreateCredit
#print axioms unknownCellBlocks
#print axioms exceededCellBlocks
#print axioms rosterRequired
end RiskVerification
