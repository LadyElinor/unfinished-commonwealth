import Std

set_option autoImplicit false
namespace Commonwealth.Formation

structure Scope where
  subject : Nat
  actor : Nat
  act : Nat
  resource : Nat
  purpose : Nat
  revision : Nat
  epoch : Nat
  deriving DecidableEq, Repr

structure Bound where
  scope : Scope
  issued : Nat
  expires : Nat
  checked : Option Bool
  live : Option Bool
  deriving Repr

structure Consent where
  binding : Bound
  informed : Option Bool
  voluntary : Option Bool
  deriving Repr

structure Mandate where
  binding : Bound
  independentBasis : Option Bool
  legitimate : Option Bool
  deriving Repr

structure Safeguards where
  binding : Bound
  conscienceFree : Option Bool
  unconditionedEssentials : Option Bool
  effectiveExit : Option Bool
  protectedDissent : Option Bool
  privacy : Option Bool
  harmFloorMet : Option Bool
  deriving Repr

structure ClaimReview where
  binding : Bound
  relevant : Option Bool
  independentlySupported : Option Bool
  deriving Repr

inductive Kind where
  | practice | sacrifice
  deriving DecidableEq, Repr

structure Proposal where
  scope : Scope
  now : Nat
  kind : Kind
  publicReliance : Option Bool
  resourceOwner : Nat
  protectedDutiesPreserved : Option Bool
  deriving Repr

def checked (v : Option Bool) : Bool := v == some true

def boundOK (p : Proposal) (b : Bound) : Bool :=
  decide (p.scope = b.scope) && decide (b.issued ≤ p.now) &&
    decide (p.now < b.expires) && checked b.checked && checked b.live

def consentOK (p : Proposal) (c : Option Consent) : Bool :=
  (c.map (fun x => boundOK p x.binding && checked x.informed && checked x.voluntary)).getD false

def mandateOK (p : Proposal) (m : Option Mandate) : Bool :=
  (m.map (fun x => boundOK p x.binding && checked x.independentBasis && checked x.legitimate)).getD false

def safeguardsOK (p : Proposal) (s : Option Safeguards) : Bool :=
  (s.map (fun x => boundOK p x.binding && checked x.conscienceFree &&
    checked x.unconditionedEssentials && checked x.effectiveExit &&
    checked x.protectedDissent && checked x.privacy && checked x.harmFloorMet)).getD false

def claimOK (p : Proposal) (c : Option ClaimReview) : Bool :=
  match p.publicReliance with
  | some false => true
  | some true =>
    (c.map (fun x => boundOK p x.binding && checked x.relevant &&
      checked x.independentlySupported)).getD false
  | none => false

def sacrificeOK (p : Proposal) : Bool :=
  match p.kind with
  | .practice => true
  | .sacrifice => decide (p.resourceOwner = p.scope.subject) && checked p.protectedDutiesPreserved

def eligible (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) : Bool :=
  consentOK p c && mandateOK p m && safeguardsOK p s && claimOK p r && sacrificeOK p

-- A formed belief, numerous adherents, reputation or urgency is not a coordinate
-- of any warrant. No such signal bypasses any gate.
theorem noConsent (p : Proposal) (m : Option Mandate) (s : Option Safeguards)
    (r : Option ClaimReview) : eligible p none m s r = false := by
  simp [eligible, consentOK]

theorem noMandate (p : Proposal) (c : Option Consent) (s : Option Safeguards)
    (r : Option ClaimReview) : eligible p c none s r = false := by
  simp [eligible, mandateOK]

theorem mismatchedBinding (p : Proposal) (b : Bound) (h : p.scope ≠ b.scope) :
    boundOK p b = false := by simp [boundOK, h]

theorem exactExpiry (p : Proposal) (b : Bound) (h : b.expires ≤ p.now) :
    boundOK p b = false := by
  have hn : ¬ p.now < b.expires := Nat.not_lt.mpr h
  simp [boundOK, hn]

theorem revokedBinding (p : Proposal) (b : Bound) (h : b.live ≠ some true) :
    boundOK p b = false := by
  cases hl : b.live with
  | none => simp [boundOK, checked, hl]
  | some v => cases v <;> simp_all [boundOK, checked]

theorem privateTestimonyNoPublicProof (p : Proposal) (h : p.publicReliance = some false) :
    claimOK p none = true := by simp [claimOK, h]

theorem consequentialClaimNeedsEvidence (p : Proposal) (h : p.publicReliance = some true) :
    claimOK p none = false := by simp [claimOK, h]

theorem unknownRelianceFails (p : Proposal) (r : Option ClaimReview)
    (h : p.publicReliance = none) : claimOK p r = false := by simp [claimOK, h]

theorem noOtherSacrifice (p : Proposal) (h : p.kind = .sacrifice)
    (owner : p.resourceOwner ≠ p.scope.subject) : sacrificeOK p = false := by
  simp [sacrificeOK, h, owner]

theorem dependentDutiesProtected (p : Proposal) (h : p.kind = .sacrifice)
    (d : p.protectedDutiesPreserved = some false) : sacrificeOK p = false := by
  simp [sacrificeOK, h, d, checked]

theorem coercionBlocks (p : Proposal) (s : Safeguards) (h : s.conscienceFree = some false) :
    safeguardsOK p (some s) = false := by simp [safeguardsOK, checked, h]

theorem noCompensation (p : Proposal) (c : Option Consent) (m : Option Mandate)
    (s : Option Safeguards) (r : Option ClaimReview) (h : safeguardsOK p s = false) :
    eligible p c m s r = false := by simp [eligible, h]

structure DutyKey where
  duty : Nat
  debtor : Nat
  beneficiary : Nat
  episode : Nat
  deriving DecidableEq, Repr

structure Duty where
  key : DutyKey
  established : Option Bool
  deriving Repr

structure Receipt where
  key : DutyKey
  fulfilled : Option Bool
  independentlyVerified : Option Bool
  deriving Repr

inductive DutyStatus where
  | unresolved | notEstablished | settled | open
  deriving DecidableEq, Repr

def receiptOK (d : Duty) (r : Receipt) : Bool :=
  decide (d.key = r.key) && checked r.fulfilled && checked r.independentlyVerified

def dutyStatus (d : Duty) (r : Option Receipt) : DutyStatus :=
  match d.established with
  | none => .unresolved
  | some false => .notEstablished
  | some true => if (r.map (receiptOK d)).getD false then .settled else .open

theorem leavingNotReceipt (d : Duty) (h : d.established = some true) :
    dutyStatus d none = .open := by simp [dutyStatus, h]

theorem differingDutyNotSettled (d : Duty) (r : Receipt) (h : d.established = some true)
    (k : d.key ≠ r.key) : dutyStatus d (some r) = .open := by
  simp [dutyStatus, receiptOK, h, k]

theorem unknownDutyUnresolved (d : Duty) (r : Option Receipt) (h : d.established = none) :
    dutyStatus d r = .unresolved := by simp [dutyStatus, h]

#print axioms noConsent
#print axioms noMandate
#print axioms mismatchedBinding
#print axioms exactExpiry
#print axioms revokedBinding
#print axioms privateTestimonyNoPublicProof
#print axioms consequentialClaimNeedsEvidence
#print axioms unknownRelianceFails
#print axioms noOtherSacrifice
#print axioms dependentDutiesProtected
#print axioms coercionBlocks
#print axioms noCompensation
#print axioms leavingNotReceipt
#print axioms differingDutyNotSettled
#print axioms unknownDutyUnresolved

end Commonwealth.Formation
