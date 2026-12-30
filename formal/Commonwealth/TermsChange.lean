import Std

set_option autoImplicit false
namespace TermsChange

/-- A checked fact is not a promise or an unknown. The caller must establish provenance. -/
def checked (v : Option Bool) : Bool := v == some true

structure Ordinary where
  oldRevision : Nat
  newRevision : Nat
  noticeRevision : Nat
  consentRevision : Nat
  noticeTime : Nat
  effectiveTime : Nat
  minNotice : Nat
  noticeVerified : Option Bool
  informedOptIn : Option Bool
  oldAccessVerified : Option Bool
  portableVerified : Option Bool
  protectedChallenge : Option Bool
  accountableOwner : Option Bool
  deadline : Nat
  migrationReady : Nat
  nonRetaliation : Option Bool
  deriving Repr

/-- This is a sufficient screen for a material change, not a grant or a legal conclusion.
    A refusal route must have been independently checked against the actual migration horizon. -/
def ordinaryOK (x : Ordinary) : Bool :=
  decide (x.oldRevision < x.newRevision) &&
  decide (0 < x.minNotice) &&
  x.noticeRevision == x.newRevision &&
  x.consentRevision == x.newRevision &&
  decide (x.noticeTime + x.minNotice ≤ x.effectiveTime) &&
  checked x.noticeVerified && checked x.informedOptIn &&
  checked x.oldAccessVerified && checked x.portableVerified &&
  checked x.protectedChallenge && checked x.accountableOwner &&
  decide (x.migrationReady ≤ x.deadline) && checked x.nonRetaliation

theorem zeroNoticeFails (x : Ordinary) (h : x.minNotice = 0) :
    ordinaryOK x = false := by simp [ordinaryOK, h]

theorem silenceFails (x : Ordinary) (h : x.informedOptIn = none) :
    ordinaryOK x = false := by simp [ordinaryOK, h, checked]

theorem staleConsentFails (x : Ordinary) (h : x.consentRevision ≠ x.newRevision) :
    ordinaryOK x = false := by simp [ordinaryOK, h]

theorem shortExitFails (x : Ordinary) (h : ¬ x.migrationReady ≤ x.deadline) :
    ordinaryOK x = false := by simp [ordinaryOK, h]

theorem unusableExportFails (x : Ordinary) (h : x.portableVerified = some false) :
    ordinaryOK x = false := by simp [ordinaryOK, h, checked]

theorem challengeFails (x : Ordinary) (h : x.protectedChallenge = none) :
    ordinaryOK x = false := by simp [ordinaryOK, h, checked]

structure Emergency where
  episodeStart : Nat
  start : Nat
  now : Nat
  expires : Nat
  maxDuration : Nat
  necessary : Option Bool
  scopeVerified : Option Bool
  leastIntrusive : Option Bool
  independentReview : Option Bool
  noticeOrRecordedDeferral : Option Bool
  reviewDue : Nat
  deriving Repr

/-- Half-open expiry. Episode start is a separately verified stable key, not reset on renewal. -/
def emergencyOK (x : Emergency) : Bool :=
  decide (x.episodeStart ≤ x.start) && decide (x.start ≤ x.now) &&
  decide (x.now < x.expires) && decide (x.expires ≤ x.episodeStart + x.maxDuration) &&
  decide (x.now ≤ x.reviewDue) &&
  checked x.necessary && checked x.scopeVerified && checked x.leastIntrusive &&
  checked x.independentReview && checked x.noticeOrRecordedDeferral

theorem expiredEmergencyFails (x : Emergency) (h : ¬ x.now < x.expires) :
    emergencyOK x = false := by simp [emergencyOK, h]

theorem cumulativeLimit (x : Emergency) (h : ¬ x.expires ≤ x.episodeStart + x.maxDuration) :
    emergencyOK x = false := by simp [emergencyOK, h]

/-- Permission screens and actual delivery are different questions. -/
structure Outcome where
  requiredScope : Nat
  receiptScope : Nat
  requiredRevision : Nat
  receiptRevision : Nat
  observedEffect : Option Bool
  independentReceipt : Option Bool
  remedySatisfied : Option Bool
  unansweredObjection : Bool
  deriving Repr

def closed (x : Outcome) : Bool :=
  x.requiredScope == x.receiptScope && x.requiredRevision == x.receiptRevision &&
  checked x.observedEffect && checked x.independentReceipt &&
  checked x.remedySatisfied && !x.unansweredObjection

theorem promiseNotDelivery (x : Outcome) (h : x.observedEffect = none) :
    closed x = false := by simp [closed, h, checked]

theorem wrongScope (x : Outcome) (h : x.requiredScope ≠ x.receiptScope) :
    closed x = false := by simp [closed, h]

theorem objectionKeepsOpen (x : Outcome) (h : x.unansweredObjection = true) :
    closed x = false := by simp [closed, h]

def valid : Ordinary := ⟨1,2,2,2,0,10,10,some true,some true,some true,some true,
  some true,some true,40,40,some true⟩

example : ordinaryOK valid = true := by decide
example : ordinaryOK { valid with minNotice := 0 } = false := by decide
example : ordinaryOK { valid with informedOptIn := none } = false := by decide
example : ordinaryOK { valid with migrationReady := 41 } = false := by decide
example : ordinaryOK { valid with consentRevision := 1 } = false := by decide
example : closed ⟨1,1,2,2,none,some true,some true,false⟩ = false := by decide
example : closed ⟨1,1,2,2,some true,some true,some true,false⟩ = true := by decide
example : emergencyOK ⟨0,1,2,4,4,some true,some true,some true,some true,some true,3⟩ = true := by decide
example : emergencyOK ⟨0,3,4,7,4,some true,some true,some true,some true,some true,6⟩ = false := by decide

#print axioms zeroNoticeFails
#print axioms silenceFails
#print axioms staleConsentFails
#print axioms shortExitFails
#print axioms unusableExportFails
#print axioms challengeFails
#print axioms expiredEmergencyFails
#print axioms cumulativeLimit
#print axioms promiseNotDelivery
#print axioms wrongScope
#print axioms objectionKeepsOpen
end TermsChange
