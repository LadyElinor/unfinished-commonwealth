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
  dispositionVerified : Option Bool

/-- Availability is inclusive at both ends. The last useful response
    time is a separate accountability coordinate, not an expiry. -/
def eligible (c : Concern) (r : Resolution) (now : Nat) : Prop :=
  c.issue = r.issue ∧ c.epoch = r.epoch ∧
  c.openedAt ≤ r.availableAt ∧ r.availableAt ≤ now ∧
  r.independentlyVerified = true

instance (c : Concern) (r : Resolution) (now : Nat) : Decidable (eligible c r now) := by
  unfold eligible
  infer_instance

def observes (c : Concern) (r : Resolution) (now : Nat) (value : Bool) : Prop :=
  eligible c r now ∧ r.dispositionVerified = some value

instance (c : Concern) (r : Resolution) (now : Nat) (value : Bool) :
    Decidable (observes c r now value) := by
  unfold observes
  infer_instance

/-- A single positive record is a candidate, not a list-level discharge. -/
def settles (c : Concern) (r : Resolution) (now : Nat) : Prop :=
  observes c r now true

instance (c : Concern) (r : Resolution) (now : Nat) : Decidable (settles c r now) := by
  unfold settles
  infer_instance

def opposes (c : Concern) (r : Resolution) (now : Nat) : Prop :=
  observes c r now false

def hasDisposition (c : Concern) (records : List Resolution) (now : Nat)
    (value : Bool) : Bool :=
  records.any (fun r => decide (observes c r now value))

theorem hasDisposition_iff (c : Concern) (records : List Resolution) (now : Nat)
    (value : Bool) :
    hasDisposition c records now value = true ↔
      ∃ r, r ∈ records ∧ observes c r now value := by
  simp [hasDisposition, List.any_eq_true]

inductive ConcernStatus where
  | unresolved | conflict | settled
  deriving DecidableEq, Repr

def concernStatus (c : Concern) (records : List Resolution) (now : Nat) : ConcernStatus :=
  if hasDisposition c records now true then
    if hasDisposition c records now false then .conflict else .settled
  else .unresolved

def unresolved (c : Concern) (records : List Resolution) (now : Nat) : Prop :=
  concernStatus c records now = .unresolved

def conflicting (c : Concern) (records : List Resolution) (now : Nat) : Prop :=
  concernStatus c records now = .conflict

def settled (c : Concern) (records : List Resolution) (now : Nat) : Prop :=
  concernStatus c records now = .settled

def pending (c : Concern) (records : List Resolution) (now : Nat) : Prop :=
  ¬ settled c records now

instance (c : Concern) (records : List Resolution) (now : Nat) :
    Decidable (pending c records now) := by
  unfold pending settled
  infer_instance

def overdue (c : Concern) (now : Nat) : Bool := decide (c.usefulBy ≤ now)

theorem settled_iff (c : Concern) (records : List Resolution) (now : Nat) :
    settled c records now ↔
      (∃ r, r ∈ records ∧ observes c r now true) ∧
      ¬ (∃ r, r ∈ records ∧ observes c r now false) := by
  rw [← hasDisposition_iff c records now true, ← hasDisposition_iff c records now false]
  cases hp : hasDisposition c records now true <;>
    cases hn : hasDisposition c records now false <;>
    simp [settled, concernStatus, hp, hn]

theorem conflicting_iff (c : Concern) (records : List Resolution) (now : Nat) :
    conflicting c records now ↔
      (∃ r, r ∈ records ∧ observes c r now true) ∧
      (∃ r, r ∈ records ∧ observes c r now false) := by
  rw [← hasDisposition_iff c records now true, ← hasDisposition_iff c records now false]
  cases hp : hasDisposition c records now true <;>
    cases hn : hasDisposition c records now false <;>
    simp [conflicting, concernStatus, hp, hn]

theorem unresolved_iff (c : Concern) (records : List Resolution) (now : Nat) :
    unresolved c records now ↔ ¬ (∃ r, r ∈ records ∧ observes c r now true) := by
  rw [← hasDisposition_iff c records now true]
  cases hp : hasDisposition c records now true <;>
    cases hn : hasDisposition c records now false <;>
    simp [unresolved, concernStatus, hp, hn]

/-- Neither the ordering nor the number of copied reports can
    convert conflicting qualified dispositions into closure. -/
theorem contradictory_dispositions_preserve_pending (c : Concern)
    (records : List Resolution) (now : Nat)
    (positive : ∃ r, r ∈ records ∧ settles c r now)
    (negative : ∃ r, r ∈ records ∧ opposes c r now) :
    conflicting c records now ∧ pending c records now := by
  have hc : conflicting c records now :=
    (conflicting_iff c records now).2 ⟨positive, negative⟩
  refine ⟨hc, ?_⟩
  intro hs
  exact ((settled_iff c records now).1 hs).2 negative

theorem status_preserved_by_membership (c : Concern) (left right : List Resolution)
    (now : Nat) (same : ∀ r, r ∈ left ↔ r ∈ right) :
    concernStatus c left now = concernStatus c right now := by
  have flags (v : Bool) : hasDisposition c left now v = hasDisposition c right now v := by
    have eqTrue : hasDisposition c left now v = true ↔
        hasDisposition c right now v = true := by
      rw [hasDisposition_iff, hasDisposition_iff]
      constructor
      · rintro ⟨r, hr, hv⟩
        exact ⟨r, (same r).1 hr, hv⟩
      · rintro ⟨r, hr, hv⟩
        exact ⟨r, (same r).2 hr, hv⟩
    cases hl : hasDisposition c left now v <;>
      cases hr : hasDisposition c right now v <;>
      simp_all
  simp [concernStatus, flags true, flags false]

/-- Changing the contract does not change the question or close the duty. -/
structure Dossier where
  contract : Nat
  concern : Concern
  resolutions : List Resolution

def stillOpen (d : Dossier) (now : Nat) := pending d.concern d.resolutions now

theorem contract_substitution_preserves_open (d : Dossier) (newContract now : Nat) :
    stillOpen {d with contract := newContract} now ↔ stillOpen d now := by rfl

theorem contract_substitution_preserves_status (d : Dossier) (newContract now : Nat) :
    concernStatus ({d with contract := newContract} : Dossier).concern d.resolutions now =
      concernStatus d.concern d.resolutions now := by rfl

theorem wrong_epoch_cannot_settle (c : Concern) (r : Resolution) (now : Nat)
    (h : c.epoch ≠ r.epoch) : ¬ settles c r now := by
  intro s
  exact h s.1.2.1

theorem later_receipt_cannot_settle_now (c : Concern) (r : Resolution) (now : Nat)
    (h : now < r.availableAt) : ¬ settles c r now := by
  intro s
  have timely := s.1.2.2.2.1
  omega

theorem nonindependent_resolution_cannot_settle (c : Concern) (r : Resolution)
    (now : Nat) (h : r.independentlyVerified = false) : ¬ settles c r now := by
  intro s
  have independent := s.1.2.2.2.2
  simp [h] at independent

/-- Ineligible evidence is inert in either direction, not merely for closure. -/
theorem ineligible_record_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : ¬ eligible c r now) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  simp [concernStatus, hasDisposition, observes, h]

theorem missing_disposition_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : r.dispositionVerified = none) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  simp [concernStatus, hasDisposition, observes, h]

theorem future_record_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : now < r.availableAt) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  apply ineligible_record_inert
  intro e
  have timely := e.2.2.2.1
  omega

theorem preopening_record_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : r.availableAt < c.openedAt) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  apply ineligible_record_inert
  intro e
  have timely := e.2.2.1
  omega

theorem wrong_epoch_record_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : c.epoch ≠ r.epoch) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  apply ineligible_record_inert
  intro e
  exact h e.2.1

theorem nonindependent_record_inert (c : Concern) (r : Resolution) (records : List Resolution)
    (now : Nat) (h : r.independentlyVerified = false) :
    concernStatus c (r :: records) now = concernStatus c records now := by
  apply ineligible_record_inert
  intro e
  have independent := e.2.2.2.2
  simp [h] at independent

/-- The caller supplies a valid new opening time and response deadline;
    the previous epoch's evidence is retained but no longer eligible. -/
def reopen (c : Concern) (openedAt usefulBy : Nat) : Concern :=
  { c with epoch := c.epoch + 1, openedAt := openedAt, usefulBy := usefulBy }

theorem reopening_invalidates_old_records (c : Concern) (records : List Resolution)
    (openedAt usefulBy now : Nat) (old : ∀ r, r ∈ records → r.epoch = c.epoch) :
    unresolved (reopen c openedAt usefulBy) records now := by
  apply (unresolved_iff _ _ _).2
  rintro ⟨r, hr, observation⟩
  have he : c.epoch + 1 = r.epoch := observation.1.2.1
  have ho := old r hr
  omega

theorem missed_deadline_does_not_close (c : Concern) (now : Nat) :
    pending c [] now := by simp [pending, settled, concernStatus, hasDisposition]

/-- Identical receipts at different historical cutoffs: later opposing
    evidence changes the current review, not the earlier snapshot. -/
theorem later_opposition_changes_current_review :
    let c : Concern := ⟨1, 2, 1, 2⟩
    let records : List Resolution := [⟨1, 2, 2, true, some true⟩, ⟨1, 2, 3, true, some false⟩]
    concernStatus c records 2 = .settled ∧
      concernStatus c records 3 = .conflict ∧ overdue c 3 = true := by decide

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

/-- Noncompensatory advisory gate: conflict cannot be traded for funding or readiness. -/
theorem conflict_blocks_clear (s : Screen) (c : Concern) (records : List Resolution)
    (now : Nat) (h : conflicting c records now) :
    clear {s with objectionsResolved := decide (concernStatus c records now = .settled)} = false := by
  change concernStatus c records now = .conflict at h
  simp [clear, h]

#print axioms hasDisposition_iff
#print axioms settled_iff
#print axioms conflicting_iff
#print axioms unresolved_iff
#print axioms contradictory_dispositions_preserve_pending
#print axioms status_preserved_by_membership
#print axioms contract_substitution_preserves_status
#print axioms ineligible_record_inert
#print axioms missing_disposition_inert
#print axioms future_record_inert
#print axioms preopening_record_inert
#print axioms wrong_epoch_record_inert
#print axioms nonindependent_record_inert
#print axioms reopening_invalidates_old_records
#print axioms later_opposition_changes_current_review
#print axioms conflict_blocks_clear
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
