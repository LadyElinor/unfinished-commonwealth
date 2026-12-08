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

/-- Explained, attributable departures require both dated records by the review cutoff. -/
def disclosureTiming (r : Record) (notice : Option Nat) (explained : Bool) : NoticeTiming :=
  match notice with
  | none => .notEstablished
  | some n =>
    if (classify r == .diverging || classify r == .unmet) && explained && r.made ≤ n && n ≤ r.asOf then
      if n < r.acted then .beforeAction else if n = r.acted then .sameTick else .afterAction
    else .notEstablished

theorem timed_disclosure_requires_a_departure (r : Record) (notice : Option Nat) (explained : Bool)
    (timed : disclosureTiming r notice explained ≠ .notEstablished) :
    classify r = .diverging ∨ classify r = .unmet := by
  cases notice <;> cases h : classify r <;> simp_all [disclosureTiming]

theorem advance_disclosure_requires_earlier_notice (r : Record) (n : Nat) (explained : Bool)
    (h : disclosureTiming r (some n) explained = .beforeAction) : n < r.acted := by
  by_cases prior : n < r.acted
  · exact prior
  · by_cases tie : n = r.acted
    all_goals simp [disclosureTiming, prior, tie] at h <;> split at h <;> contradiction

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
