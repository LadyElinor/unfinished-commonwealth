import Std

set_option autoImplicit false
namespace Commonwealth.PublicCommitment

/-- Complete two-cutoff flows in one stipulated common, disjoint cash account. -/
structure Flow where
  funds : Nat
  ordinary : Nat
  contingent : Nat
  protectedDue : Nat

def due (f : Flow) : Nat := f.ordinary + f.contingent + f.protectedDue
def covered (opening : Nat) (a b : Flow) : Prop :=
  due a ≤ opening + a.funds ∧ due a + due b ≤ opening + a.funds + b.funds

instance (opening : Nat) (a b : Flow) : Decidable (covered opening a b) := by
  unfold covered
  infer_instance

theorem joint_covers_ordinary (opening : Nat) (a b : Flow)
    (h : covered opening a b) :
    a.ordinary ≤ opening + a.funds ∧
    a.ordinary + b.ordinary ≤ opening + a.funds + b.funds := by
  rcases h with ⟨h₁, h₂⟩
  simp only [due] at h₁ h₂
  omega

def normal : Flow := ⟨8, 5, 0, 3⟩
def earlyCall : Flow := ⟨8, 5, 4, 3⟩
def lateFunds : Flow := ⟨12, 5, 0, 3⟩
def fundedCall : Flow := ⟨12, 5, 4, 3⟩

/-- Ordinary and protected work both fit in the regular scenario.
    The same total receipts and dues in two call scenarios leave
    opposite prefix coverage results. -/
theorem matched_totals_opposite_joint_funding :
    covered 0 normal normal ∧
    earlyCall.funds + lateFunds.funds = fundedCall.funds + normal.funds ∧
    due earlyCall + due lateFunds = due fundedCall + due normal ∧
    ¬ covered 0 earlyCall lateFunds ∧ covered 0 fundedCall normal := by decide

theorem protection_cannot_be_omitted (f : Flow) (opening : Nat)
    (h : opening + f.funds < due f) (later : Flow) :
    ¬ covered opening f later := by
  intro all
  exact (Nat.not_le_of_gt h) all.1

/-- Issue identity is independent of the contract used to route payment.
    Epoch changes when the material concern reopens. -/
structure Concern where
  issue : Nat
  epoch : Nat
  openedAt : Nat
  usefulBy : Nat

structure Resolution where
  issue : Nat
  epoch : Nat
  availableAt : Nat
  independentlyVerified : Bool
  dispositionVerified : Bool

def settles (c : Concern) (r : Resolution) (now : Nat) : Prop :=
  c.issue = r.issue ∧ c.epoch = r.epoch ∧
  c.openedAt ≤ r.availableAt ∧ r.availableAt ≤ now ∧
  r.independentlyVerified = true ∧ r.dispositionVerified = true

instance (c : Concern) (r : Resolution) (now : Nat) : Decidable (settles c r now) := by
  unfold settles
  infer_instance

def pending (c : Concern) (records : List Resolution) (now : Nat) : Prop :=
  ¬ ∃ r, r ∈ records ∧ settles c r now

/-- Changing the contract does not change the question or close the duty. -/
structure Dossier where
  contract : Nat
  concern : Concern
  resolutions : List Resolution

def stillOpen (d : Dossier) (now : Nat) := pending d.concern d.resolutions now

theorem contract_substitution_preserves_open (d : Dossier) (newContract now : Nat) :
    stillOpen {d with contract := newContract} now ↔ stillOpen d now := by rfl

theorem wrong_epoch_cannot_settle (c : Concern) (r : Resolution) (now : Nat)
    (h : c.epoch ≠ r.epoch) : ¬ settles c r now := by
  intro s
  exact h s.2.1

theorem later_receipt_cannot_settle_now (c : Concern) (r : Resolution) (now : Nat)
    (h : now < r.availableAt) : ¬ settles c r now := by
  intro s
  have timely := s.2.2.2.1
  omega

theorem nonindependent_resolution_cannot_settle (c : Concern) (r : Resolution)
    (now : Nat) (h : r.independentlyVerified = false) : ¬ settles c r now := by
  intro s
  have independent := s.2.2.2.2.1
  simp [h] at independent

theorem missed_deadline_does_not_close (c : Concern) (now : Nat) :
    pending c [] now := by simp [pending]

/-- Two equally weighted states. Support and fee are nonnegative
    nonrepayable transfers and the action-specific charge. -/
structure Payoff where
  good : Int
  bad : Int
  goodSupport : Nat
  badSupport : Nat
  fee : Nat

def baseScore (p : Payoff) : Int := p.good + p.bad
def transferScore (p : Payoff) : Int :=
  (p.goodSupport : Int) + (p.badSupport : Int) - 2 * (p.fee : Int)
def supportedScore (p : Payoff) : Int := baseScore p + transferScore p
def strictReversal (a b : Payoff) : Prop :=
  baseScore b < baseScore a ∧ supportedScore a < supportedScore b

instance (a b : Payoff) : Decidable (strictReversal a b) := by
  unfold strictReversal
  infer_instance

theorem reversal_threshold (a b : Payoff) :
    strictReversal a b ↔
      0 < baseScore a - baseScore b ∧
        baseScore a - baseScore b < transferScore b - transferScore a := by
  unfold strictReversal supportedScore
  omega

/-- Findings for separate gates are inputs, not declarations of power. -/
structure Screen where
  readiness : Bool
  jointFunding : Bool
  objectionsResolved : Bool
  termsReviewed : Bool

def clear (s : Screen) : Bool :=
  s.readiness && s.jointFunding && s.objectionsResolved && s.termsReviewed

theorem funding_not_compensable (s : Screen) (h : s.jointFunding = false) :
    clear s = false := by simp [clear, h]

theorem objection_not_compensable (s : Screen) (h : s.objectionsResolved = false) :
    clear s = false := by simp [clear, h]

theorem clear_requires_terms_and_readiness (s : Screen) (h : clear s = true) :
    s.termsReviewed = true ∧ s.readiness = true := by
  rcases s with ⟨ready, funding, resolved, terms⟩
  cases ready <;> cases funding <;> cases resolved <;> cases terms <;> simp [clear] at *

#print axioms joint_covers_ordinary
#print axioms matched_totals_opposite_joint_funding
#print axioms protection_cannot_be_omitted
#print axioms contract_substitution_preserves_open
#print axioms wrong_epoch_cannot_settle
#print axioms later_receipt_cannot_settle_now
#print axioms nonindependent_resolution_cannot_settle
#print axioms missed_deadline_does_not_close
#print axioms reversal_threshold
#print axioms funding_not_compensable
#print axioms objection_not_compensable
#print axioms clear_requires_terms_and_readiness

end Commonwealth.PublicCommitment
