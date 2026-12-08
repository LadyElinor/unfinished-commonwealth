import Commonwealth.Workshop

namespace Commonwealth

namespace Finance
inductive Metric where
  | allegedLoss | estimatedLoss | annualizedSavings | settlementAmount
  | restitutionOrdered | actualRecovery | improperPayment
  deriving Repr, DecidableEq

structure Entry where
  metric : Metric
  currency : String
  period : String
  amountMinor : Nat
  coverage : List String
  deriving Repr, DecidableEq

/-- Amounts carry the same metric, currency and time basis. Coverage labels
    are declarations supplied by a curator. The input adapter validates text. -/
def comparableTotal (rows : List Entry) : Option Nat := do
  let first ← rows.head?
  guard (rows.all fun r => r.metric == first.metric && r.currency == first.currency &&
    r.period == first.period && !r.coverage.isEmpty && r.amountMinor ≤ 10^18)
  guard (rows.flatMap Entry.coverage).Nodup
  return (rows.map Entry.amountMinor).sum

theorem overlap_refused (xs : List Entry) (overlap : ¬ (xs.flatMap Entry.coverage).Nodup) :
    comparableTotal xs = none := by
  cases xs <;> simp_all [comparableTotal, guard]
end Finance

namespace Commitment
inductive Condition where | met | unmet | unknown deriving Repr, DecidableEq
inductive Status where
  | future | unattributed | predates | nonspecific | conditionUnmet | conditionUnknown
  | proposed | fulfilled | fulfilledLate | diverging | unmet
  deriving Repr, DecidableEq

structure Record where
  made : Nat
  due : Nat
  acted : Nat
  asOf : Nat
  attributable : Bool
  specific : Bool
  proposal : Bool
  agrees : Bool
  condition : Condition
  deriving Repr, DecidableEq

def classify (r : Record) : Status :=
  if max r.made r.acted > r.asOf then .future
  else if !r.attributable then .unattributed
  else if r.acted < r.made then .predates
  else if !r.specific then .nonspecific
  else if r.condition == .unmet then .conditionUnmet
  else if r.condition == .unknown then .conditionUnknown
  else if r.proposal then .proposed
  else if r.agrees then (if r.acted ≤ r.due then .fulfilled else .fulfilledLate)
  else if r.asOf < r.due then .diverging else .unmet

inductive NoticeTiming where
  | beforeAction | sameTick | afterAction | notEstablished
  deriving Repr, DecidableEq

/-- A stable version can be assigned prospectively and referenced by the eventual action. -/
structure Change where
  actor : String
  topic : String
  actual : String
  revision : String
  deriving Repr, DecidableEq

structure Subject where
  promise : Option String  -- exact clause and version, when supplied
  change : Option Change
  deriving Repr, DecidableEq

structure Notice where
  promises : List String
  change : Change
  issued : Nat
  filed : Nat
  explained : Bool
  deriving Repr, DecidableEq

def disclosureTiming (r : Record) (s : Subject) (notice : Option Notice) : NoticeTiming :=
  match notice with
  | none => .notEstablished
  | some n =>
    if (classify r == .diverging || classify r == .unmet) && n.explained &&
        s.promise.any n.promises.contains && s.change == some n.change &&
        r.made ≤ n.issued && n.issued ≤ n.filed && n.filed ≤ r.asOf then
      if n.filed < r.acted then .beforeAction
      else if n.issued == r.acted && n.filed == r.acted then .sameTick
      else if r.acted < n.issued then .afterAction
      else .notEstablished
    else .notEstablished

theorem timed_disclosure_requires_a_departure (r : Record) (s : Subject) (n : Option Notice)
    (timed : disclosureTiming r s n ≠ .notEstablished) :
    classify r = .diverging ∨ classify r = .unmet := by
  cases n <;> cases h : classify r <;> simp_all [disclosureTiming]

theorem advance_disclosure_requires_earlier_notice (r : Record) (s : Subject) (n : Notice)
    (h : disclosureTiming r s (some n) = .beforeAction) :
    n.issued < r.acted ∧ n.filed < r.acted := by
  simp only [disclosureTiming] at h
  split at h
  · rename_i valid
    simp only [Bool.and_eq_true, decide_eq_true_eq] at valid
    split at h
    · rename_i before
      exact ⟨Nat.lt_of_le_of_lt valid.1.2 before, before⟩
    · split at h <;> simp_all <;> split at h <;> contradiction
  · contradiction

theorem timed_disclosure_requires_exact_coverage (r : Record) (s : Subject) (n : Notice)
    (h : disclosureTiming r s (some n) ≠ .notEstablished) :
    ∃ ref, s.promise = some ref ∧ ref ∈ n.promises ∧ s.change = some n.change := by
  simp only [disclosureTiming] at h
  split at h
  · rename_i valid
    simp only [Bool.and_eq_true, beq_iff_eq] at valid
    have member := valid.1.1.1.1.2
    cases hRef : s.promise with
    | none => simp [hRef] at member
    | some ref => exact ⟨ref, rfl, by simpa [hRef] using member, valid.1.1.1.2⟩
  · exact False.elim (h rfl)

/-- A single closure can affect two promises while its original notice covers only one. -/
theorem two_promises_require_explicit_coverage :
    let r : Record := ⟨2, 5, 5, 7, true, true, false, false, .met⟩
    let change : Change := ⟨"office", "clinic", "close-clinic", "closure-v2"⟩
    let hours : Subject := ⟨some "evening-hours-promise", some change⟩
    let visits : Subject := ⟨some "walk-in-promise", some change⟩
    let one : Notice := ⟨["evening-hours-promise"], change, 4, 4, true⟩
    let both := {one with promises := ["evening-hours-promise", "walk-in-promise"]}
    disclosureTiming r hours (some one) = .beforeAction ∧
    disclosureTiming r visits (some one) = .notEstablished ∧
    disclosureTiming r hours (some both) = .beforeAction ∧
    disclosureTiming r visits (some both) = .beforeAction ∧
    disclosureTiming r {visits with promise := none} (some both) = .notEstablished ∧
    disclosureTiming r hours (some {one with filed := 6}) = .notEstablished := by decide

theorem proposal_cannot_fulfil (r : Record) (h : r.proposal = true) :
    classify r ≠ .fulfilled ∧ classify r ≠ .fulfilledLate := by
  simp [classify, h]; split <;> simp_all <;> repeat' first | split | decide
end Commitment

namespace Repair
inductive Result where | pass | fail | inconclusive deriving Repr, DecidableEq
structure Check where
  atTick : Nat
  criterion : String
  reviewer : String
  result : Result
  deriving Repr, DecidableEq
structure Episode where
  implemented : Option Nat
  criterion : String
  decisionController : String
  implementer : String
  checks : List Check
  deriving Repr, DecidableEq
inductive Status where
  | failedIndependent | adverse | supported | unverified | ordered
  deriving Repr, DecidableEq

def qualified (e : Episode) (c : Check) : Bool :=
  e.implemented.any (· < c.atTick) && c.criterion == e.criterion &&
    c.reviewer != e.decisionController && c.reviewer != e.implementer

def assess (e : Episode) : Status :=
  let qs := e.checks.filter (qualified e)
  if qs.any (·.result == .fail) then .failedIndependent
  else if e.checks.any (·.result == .fail) then .adverse
  else if !qs.isEmpty && qs.all (·.result == .pass) then .supported
  else if e.implemented.isSome then .unverified else .ordered

theorem independent_failure_survives_later_checks (e : Episode) (c : Check)
    (present : c ∈ e.checks) (q : qualified e c = true) (f : c.result = .fail)
    (later : List Check) : assess {e with checks := e.checks ++ later} = .failedIndependent := by
  have retained : c ∈ ((e.checks ++ later).filter (qualified e)) :=
    List.mem_filter.mpr ⟨List.mem_append_left _ present, q⟩
  have failed : ((e.checks ++ later).filter (qualified e)).any (·.result == .fail) = true :=
    List.any_eq_true.mpr ⟨c, retained, by simp [f]⟩
  unfold assess
  change (if ((e.checks ++ later).filter (qualified e)).any (·.result == .fail) then _ else _) = _
  rw [failed]
  rfl

def reviewerEligible (clear : Bool) (available now load capacity : Nat)
    (reviewer proposer affected : String) : Bool :=
  clear && available ≤ now && load < capacity && reviewer != proposer && reviewer != affected

theorem affected_controller_cannot_review (clear : Bool) (available now load capacity : Nat)
    (reviewer proposer : String) :
    reviewerEligible clear available now load capacity reviewer proposer reviewer = false := by
  simp [reviewerEligible]
end Repair
end Commonwealth
