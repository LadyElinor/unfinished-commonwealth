namespace Forgiveness

inductive Stance where
  | none | forgiven | declined
  deriving DecidableEq

inductive Disposition where
  | none | fulfilled | released
  deriving DecidableEq

inductive Action where
  | acknowledge | publish | closeClaim | restoreRole | changeSupport
  | eraseRequiredEvidence | inferReconciliation | resumeContact | offerProgram
  deriving DecidableEq

/-- Checked projections. A true assertion is not itself evidence. No inward
    state, clinical outcome, legal determination or authority is inferred. -/
structure Facts where
  stance : Stance
  personal_bound : Bool
  personal_verified : Bool
  voluntary : Bool
  record_consent : Bool
  publish_consent : Bool
  disposition : Disposition
  disposition_bound : Bool
  disposition_verified : Bool
  disposition_independent : Bool
  disposition_authorized : Bool
  disposition_contested : Bool
  release_voluntary : Bool
  mandate_bound : Bool
  mandate_verified : Bool
  mandate_current : Bool
  mandate_independent : Bool
  safe : Bool
  dissent_protected : Bool
  support_grounds : Bool
  support_conditioned : Bool
  continuity : Bool
  contact_consent : Bool
  evidence_preserved : Bool
  decline_without_penalty : Bool

def recordable (f : Facts) : Bool :=
  decide (f.stance ≠ .none) && f.personal_bound && f.personal_verified &&
    f.voluntary && f.record_consent

def allows (a : Action) (f : Facts) : Bool :=
  match a with
  | .acknowledge => recordable f
  | .publish => recordable f && f.publish_consent
  | .closeClaim =>
    decide (f.disposition ≠ .none) && f.disposition_bound &&
      f.disposition_verified && f.disposition_independent &&
      f.disposition_authorized && !f.disposition_contested &&
      (decide (f.disposition = .fulfilled) || f.release_voluntary)
  | .restoreRole =>
    f.mandate_bound && f.mandate_verified && f.mandate_current &&
      f.mandate_independent && f.safe && f.dissent_protected
  | .changeSupport =>
    f.support_grounds && !f.support_conditioned && f.continuity &&
      f.safe && f.dissent_protected
  | .eraseRequiredEvidence => false
  | .inferReconciliation => false
  | .resumeContact => f.contact_consent && f.safe && f.dissent_protected
  | .offerProgram =>
    f.safe && f.dissent_protected && f.continuity && f.evidence_preserved &&
      f.decline_without_penalty && !f.support_conditioned

theorem silenceNotStatement (f : Facts) :
    allows .acknowledge { f with stance := .none } = false := by
  simp [allows, recordable]

theorem noSpeakingForAnother (f : Facts) :
    allows .acknowledge { f with personal_bound := false } = false := by
  simp [allows, recordable]

theorem noCoercedStatement (f : Facts) :
    allows .acknowledge { f with voluntary := false } = false := by
  simp [allows, recordable]

theorem noPublicationWithoutPermission (f : Facts) :
    allows .publish { f with publish_consent := false } = false := by
  simp [allows]

theorem forgivenessNotDischarge (f : Facts) :
    allows .closeClaim { f with disposition := .none } = false := by
  simp [allows]

theorem wrongClaimRemainsOpen (f : Facts) :
    allows .closeClaim { f with disposition_bound := false } = false := by
  simp [allows]

theorem contestedClaimRemainsOpen (f : Facts) :
    allows .closeClaim { f with disposition_contested := true } = false := by
  simp [allows]

theorem independentDischargeRequired (f : Facts) :
    allows .closeClaim { f with disposition_independent := false } = false := by
  simp [allows]

theorem coercedReleaseRejected (f : Facts) :
    allows .closeClaim { f with disposition := .released, release_voluntary := false } = false := by
  simp [allows]

theorem noRestoredExpiredPower (f : Facts) :
    allows .restoreRole { f with mandate_current := false } = false := by
  simp [allows]

theorem noConditionedSupport (f : Facts) :
    allows .changeSupport { f with support_conditioned := true } = false := by
  simp [allows]

theorem contactNeedsSeparateConsent (f : Facts) :
    allows .resumeContact { f with contact_consent := false } = false := by
  simp [allows]

theorem noEvidenceErasure (f : Facts) :
    allows .eraseRequiredEvidence f = false := rfl

theorem noInnerStateInference (f : Facts) :
    allows .inferReconciliation f = false := rfl

theorem protectRefusal (f : Facts) :
    allows .offerProgram { f with decline_without_penalty := false } = false := by
  simp [allows]

theorem protectEvidence (f : Facts) :
    allows .offerProgram { f with evidence_preserved := false } = false := by
  simp [allows]

theorem continuingSafety (f : Facts) :
    allows .offerProgram { f with safe := false } = false := by
  simp [allows]

/-- A personal statement (or absence) cannot alter any other permission.
    This does not determine whether the checked projections are truthful. -/
theorem stanceNoninterference (a : Action) (f : Facts) (s : Stance)
    (h₁ : a ≠ .acknowledge) (h₂ : a ≠ .publish) :
    allows a { f with stance := s } = allows a f := by
  cases a <;> simp_all [allows]

/-- Even the associated recording and disclosure flags convey no other permission. -/
theorem personalRecordNoninterference (a : Action) (f : Facts) (s : Stance)
    (b v w r p : Bool) (h₁ : a ≠ .acknowledge) (h₂ : a ≠ .publish) :
    allows a { f with stance := s, personal_bound := b, personal_verified := v,
      voluntary := w, record_consent := r, publish_consent := p } = allows a f := by
  cases a <;> simp_all [allows]

#print axioms silenceNotStatement
#print axioms noSpeakingForAnother
#print axioms noCoercedStatement
#print axioms noPublicationWithoutPermission
#print axioms forgivenessNotDischarge
#print axioms wrongClaimRemainsOpen
#print axioms contestedClaimRemainsOpen
#print axioms independentDischargeRequired
#print axioms coercedReleaseRejected
#print axioms noRestoredExpiredPower
#print axioms noConditionedSupport
#print axioms contactNeedsSeparateConsent
#print axioms noEvidenceErasure
#print axioms noInnerStateInference
#print axioms protectRefusal
#print axioms protectEvidence
#print axioms continuingSafety
#print axioms stanceNoninterference
#print axioms personalRecordNoninterference

end Forgiveness
