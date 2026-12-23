set_option autoImplicit false
namespace Commonwealth.AnswerDispatch

/-- One fixed person, claim and act per history. Access covers the entire
    response interval. The independent intake record includes dropped reports. -/
structure Opportunity where
  version : Nat
  received : Nat
  deadline : Nat
  verified : Bool
  understandable : Bool
  accessible : Bool
  safe : Bool
  continuous : Bool
  intakeComplete : Bool
  unresolved : Bool
  deriving DecidableEq

def openToAnswer (o : Opportunity) (minimum : Nat) : Bool :=
  o.verified && o.understandable && o.accessible && o.safe && o.continuous &&
    decide (0 < minimum ∧ o.received + minimum ≤ o.deadline)

def completed (o : Opportunity) (version minimum now : Nat) : Bool :=
  openToAnswer o minimum && o.intakeComplete && !o.unresolved &&
    (o.version == version) && decide (o.deadline < now)

theorem completed_requires_access (o : Opportunity) (v m t : Nat)
    (h : completed o v m t = true) :
    openToAnswer o m = true ∧ o.version = v ∧ o.deadline < t ∧
    o.intakeComplete = true ∧ o.unresolved = false := by
  simp [completed] at h
  exact ⟨h.1.1.1.1, h.1.2, h.2, h.1.1.1.2, h.1.1.2⟩

/-- A separate temporary act. No ordinary clearance is created. -/
structure Emergency where
  necessary : Bool
  proportionate : Bool
  authorized : Bool
  expires : Nat
  reviewBy : Nat

structure Duties where
  expires : Nat
  reviewBy : Nat
  notify : Bool
  review : Bool
  repairAssessment : Bool

def intervene (e : Emergency) (now limit : Nat) : Option Duties :=
  if e.necessary && e.proportionate && e.authorized &&
      decide (now < e.reviewBy ∧ e.reviewBy ≤ e.expires ∧ e.expires ≤ now + limit)
  then some ⟨e.expires, e.reviewBy, true, true, true⟩ else none

theorem duties_survive (e : Emergency) (t limit : Nat) (d : Duties)
    (h : intervene e t limit = some d) :
    d.notify = true ∧ d.review = true ∧ d.repairAssessment = true := by
  unfold intervene at h
  split at h
  · cases h
    exact ⟨rfl, rfl, rfl⟩
  · contradiction

/-- One fixed act and revision. A material change advances the evidence version. -/
structure State where
  version : Nat
  cleared : Option Nat
  stayed : Bool
  sent : Bool
  minimum : Nat
  now : Nat
  opportunity : Option Opportunity
  deriving DecidableEq

inductive Event where
  | material
  | handoff
  | record (o : Opportunity)
  | tick
  | note
  | stay
  | lift
  | authorize (version : Nat)
  | revoke
  | dispatch
  deriving DecidableEq

def ready (s : State) : Bool :=
  !s.sent && !s.stayed && s.cleared == some s.version &&
    s.opportunity.any (fun o => completed o s.version s.minimum s.now)

/-- Authorization and stay events are assumed to come from the proper office. -/
def step (s : State) : Event → State
  | .material => {s with version := s.version + 1, cleared := none, opportunity := none}
  | .handoff => {s with cleared := none}
  | .record o => {s with opportunity := if o.version == s.version then some o else none}
  | .tick => {s with now := s.now + 1}
  | .note => s
  | .stay => {s with stayed := true}
  | .lift => {s with stayed := false}
  | .authorize v => if v == s.version then {s with cleared := some v} else s
  | .revoke => {s with cleared := none}
  | .dispatch => if ready s then {s with sent := true} else s

def run (s : State) (xs : List Event) : State := xs.foldl step s

/-- Even a late approval for an older file cannot revive the cleared state. -/
theorem blocked (s : State) (xs : List Event) (k : Nat)
    (current : k ≤ s.version) (empty : s.cleared = none)
    (old : ∀ v, Event.authorize v ∈ xs → v < k) :
    (run s xs).cleared = none ∧ (run s xs).sent = s.sent := by
  induction xs generalizing s with
  | nil => exact ⟨empty, rfl⟩
  | cons e es ih =>
    have facts : k ≤ (step s e).version ∧ (step s e).cleared = none ∧
        (step s e).sent = s.sent := by
      cases e with
      | authorize v =>
        have earlier := old v (by simp)
        have ne : v ≠ s.version := by omega
        simp [step, ne, current, empty]
      | material => exact ⟨Nat.le.step current, rfl, rfl⟩
      | dispatch =>
        have off : ready s = false := by simp [ready, empty]
        simp [step, off, current, empty]
      | _ => simp [step, current, empty]
    have tail := ih (step s e) facts.1 facts.2.1
      (fun v h => old v (List.mem_cons_of_mem _ h))
    exact ⟨tail.1, tail.2.trans facts.2.2⟩

theorem after_change (s : State) (xs : List Event)
    (old : ∀ v, Event.authorize v ∈ xs → v ≤ s.version) :
    (run s (.material :: xs)).sent = s.sent := by
  exact (blocked (step s .material) xs (s.version + 1) (Nat.le_refl _) rfl
    (fun v h => Nat.lt_succ_of_le (old v h))).2

theorem stay_survives_review (s : State) (v : Nat) :
    ready (step (step s .stay) (.authorize v)) = false := by
  simp [step]
  split <;> simp [ready]

theorem sent_persists (s : State) (xs : List Event) (h : s.sent = true) :
    (run s xs).sent = true := by
  induction xs generalizing s with
  | nil => exact h
  | cons e es ih =>
    apply ih (step s e)
    cases e <;> simp [step, ready, h]
    split <;> simp [h]

end Commonwealth.AnswerDispatch
#print axioms Commonwealth.AnswerDispatch.blocked
#print axioms Commonwealth.AnswerDispatch.after_change
#print axioms Commonwealth.AnswerDispatch.stay_survives_review
#print axioms Commonwealth.AnswerDispatch.sent_persists

namespace Commonwealth.AnswerDispatch
theorem dispatch_requires_opportunity (s : State) (before : s.sent = false)
    (after : (step s .dispatch).sent = true) :
    ∃ o, s.opportunity = some o ∧ completed o s.version s.minimum s.now = true := by
  by_cases h : ready s = true
  · cases ho : s.opportunity with
    | none => simp [ready, ho] at h
    | some o =>
      simp [ready, ho] at h
      exact ⟨o, rfl, h.2⟩
  · simp [step, h, before] at after
end Commonwealth.AnswerDispatch
#print axioms Commonwealth.AnswerDispatch.dispatch_requires_opportunity

namespace Commonwealth.AnswerDispatch
/-- Even an outstanding review cannot extend a provisional act. -/
def temporaryLive (d : Duties) (now : Nat) : Bool :=
  decide (now < d.expires ∧ now < d.reviewBy)

theorem overdue_stops (d : Duties) (now : Nat) (h : d.reviewBy ≤ now) :
    temporaryLive d now = false := by
  simp [temporaryLive, Nat.not_lt.mpr h]

theorem no_notice_no_send (s : State) (h : s.opportunity = none) :
    (step s .dispatch).sent = s.sent := by simp [step, ready, h]

theorem removing_access_blocks (s : State) (o : Opportunity) :
    ready {s with opportunity := some {o with accessible := false}} = false := by
  simp [ready, completed, openToAnswer]
end Commonwealth.AnswerDispatch
