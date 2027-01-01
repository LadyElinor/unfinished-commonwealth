import Commonwealth.DurableDelivery

/-! A serialized, single-key model. The registry identifies the immutable
operation, independently of office, session and current policy. Authenticated
source manifests, monotone clock, authority watermark and independent effect
verification are external premises. No transport is performed by this model. -/
set_option autoImplicit false
namespace AccountableSuccession
open DurableDelivery

structure Scope where
  realm : Nat
  matter : Nat
  operation : Nat
  deriving DecidableEq, Repr

structure Objection where
  id : Nat
  origin : Nat
  disposition : Nat
  deriving DecidableEq, Repr

structure State where
  scope : Scope
  intent : Nat
  remedy : Nat
  owner : Nat
  tenure : Nat
  generation : Nat
  policy : Nat
  due : Nat
  objections : List Objection
  phase : Phase
  tick : Nat
  deriving DecidableEq, Repr

structure Grant where
  scope : Scope
  intent : Nat
  owner : Nat
  tenure : Nat
  generation : Nat
  policy : Nat
  issued : Nat
  expiresBefore : Nat
  deriving DecidableEq, Repr

structure Acceptance where
  scope : Scope
  sender : Nat
  tenure : Nat
  successor : Nat
  objections : List Objection
  intent : Nat
  remedy : Nat
  due : Nat
  qualified : Bool -- authenticated acceptance and existing capacity/authority gates
  deriving DecidableEq, Repr

def handoffOK (s : State) (a : Acceptance) (now : Nat) : Bool :=
  outstanding s.phase && a.qualified &&
  decide (a.scope = s.scope ∧ a.sender = s.owner ∧ a.tenure = s.tenure ∧
    0 < a.successor ∧ a.successor ≠ s.owner ∧ a.objections = s.objections ∧ a.intent = s.intent ∧ a.remedy = s.remedy ∧
    a.due = s.due ∧ s.tick ≤ now)

def handoff (s : State) (a : Acceptance) (now : Nat) : State :=
  if handoffOK s a now then {s with owner := a.successor, tenure := s.tenure + 1, tick := now}
  else s

def bindingOK (s : State) (g : Grant) (view now : Nat) : Bool :=
  decide (g.scope = s.scope ∧ g.intent = s.intent ∧ g.owner = s.owner ∧
    g.tenure = s.tenure ∧ g.generation = s.generation ∧ view = s.generation ∧
    g.policy = s.policy ∧ g.issued ≤ now ∧ now < g.expiresBefore ∧ s.tick ≤ now ∧ now < s.due)

/-- A reservation is consumed before contact. This profile allows no automatic
retry, including after a fence. The caller must apply the existing final gate. -/
def dispatchOK (s : State) (g : Grant) (view now : Nat) (gate : Bool) : Bool :=
  gate && (s.phase == .reserved) && decide (0 < s.owner ∧ 0 < s.remedy) && bindingOK s g view now

def dispatch (s : State) (g : Grant) (view now : Nat) (gate : Bool) : State :=
  if dispatchOK s g view now gate then {s with phase := .unknown, tick := now} else s

def revoke (s : State) (policy now : Nat) : State :=
  if s.tick ≤ now then {s with generation := s.generation + 1, policy := policy, tick := now}
  else s

structure Evidence where
  scope : Scope
  intent : Nat
  attempt : Nat
  report : Report
  remedy : Nat
  independent : Bool
  verified : Bool

def evidenceOK (s : State) (e : Evidence) (now : Nat) : Bool :=
  e.independent && e.verified && decide (e.scope = s.scope ∧ e.intent = s.intent ∧
    e.attempt = 1 ∧ s.tick ≤ now ∧ s.phase ≠ .reserved ∧ 0 < s.owner ∧ 0 < s.remedy ∧
    (e.report = .repair → 0 < s.remedy ∧ e.remedy = s.remedy))

def record (s : State) (e : Evidence) (now : Nat) : State :=
  if evidenceOK s e now then {s with phase := observe s.phase e.report true, tick := now} else s

inductive Event where
  | transfer (a : Acceptance) (now : Nat)
  | start (g : Grant) (view now : Nat) (gate : Bool)
  | retire (policy now : Nat)
  | witness (e : Evidence) (now : Nat)

def step (s : State) : Event → State
  | .transfer a now => handoff s a now
  | .start g v now gate => dispatch s g v now gate
  | .retire p now => revoke s p now
  | .witness e now => record s e now

def replay (s : State) (es : List Event) : State := es.foldl step s

def spent (s : State) : Bool := s.phase != .reserved

def overdue (s : State) (now : Nat) : Bool :=
  outstanding s.phase && decide (s.due ≤ now)

/-- The duty coordinates and original objections are immutable in this bounded
model. A separate, evidenced correction procedure would amend objections. -/
def obligations (s : State) := (s.scope, s.intent, s.remedy, s.due, s.objections)

theorem step_preserves_obligations (s : State) (e : Event) :
    obligations (step s e) = obligations s := by
  cases e <;> simp only [step, handoff, dispatch, revoke, record] <;> split <;> rfl

theorem succession_preserves_open_duty (s : State) (a : Acceptance) (now : Nat) :
    (handoff s a now).phase = s.phase ∧ obligations (handoff s a now) = obligations s := by
  unfold handoff
  split <;> exact ⟨rfl, rfl⟩

theorem handoff_preserves_objection_manifest (s : State) (a : Acceptance) (now : Nat)
    (ok : handoffOK s a now = true) :
    a.objections = s.objections ∧ (handoff s a now).owner = a.successor := by
  simp only [handoffOK, Bool.and_eq_true, decide_eq_true_eq] at ok
  have h := ok.2.2.2.2.2.2.1
  have accepted : handoffOK s a now = true := by
    simp only [handoffOK, Bool.and_eq_true, decide_eq_true_eq]
    exact ok
  exact ⟨h, by simp [handoff, accepted]⟩

theorem incomplete_handoff_retains_sender (s : State) (a : Acceptance) (now : Nat)
    (bad : a.objections ≠ s.objections) : handoff s a now = s := by
  simp [handoff, handoffOK, bad]

theorem stale_authority_cannot_dispatch (s : State) (g : Grant) (view now : Nat) (gate : Bool)
    (stale : view ≠ s.generation) : dispatch s g view now gate = s := by
  simp [dispatch, dispatchOK, bindingOK, stale]

theorem succession_does_not_revive_authority (s : State) (a : Acceptance) (g : Grant)
    (t now view : Nat) (gate : Bool) (ok : handoffOK s a t = true)
    (old : g.tenure = s.tenure) :
    dispatch (handoff s a t) g view now gate = handoff s a t := by
  simp [handoff, ok, dispatch, dispatchOK, bindingOK, old]

theorem policy_change_retires_grant (s : State) (g : Grant) (p t now view : Nat)
    (gate : Bool) (current : s.tick ≤ t) (old : g.generation = s.generation) :
    dispatch (revoke s p t) g view now gate = revoke s p t := by
  simp [revoke, current, dispatch, dispatchOK, bindingOK, old]

theorem admission_requires_accountable_owner_and_remedy (s : State) (g : Grant)
    (view now : Nat) (gate : Bool) (ok : dispatchOK s g view now gate = true) :
    0 < s.owner ∧ 0 < s.remedy := by
  simp only [dispatchOK, Bool.and_eq_true, decide_eq_true_eq] at ok
  exact ok.1.2

theorem admitted_is_spent (s : State) (g : Grant) (view now : Nat) (gate : Bool)
    (ok : dispatchOK s g view now gate = true) :
    (dispatch s g view now gate).phase = .unknown ∧ spent (dispatch s g view now gate) = true := by
  simp [dispatch, ok, spent]

theorem spent_cannot_dispatch (s : State) (g : Grant) (view now : Nat) (gate : Bool)
    (used : spent s = true) : dispatch s g view now gate = s := by
  cases h : s.phase <;> simp_all [spent, dispatch, dispatchOK]

theorem step_preserves_spent (s : State) (e : Event) (used : spent s = true) :
    spent (step s e) = true := by
  cases e with
  | transfer a t => simpa only [step, spent, (succession_preserves_open_duty s a t).1] using used
  | start g v t gate => rw [step, spent_cannot_dispatch s g v t gate used]; exact used
  | retire p t => simp only [step, revoke]; split <;> exact used
  | witness ev t =>
    simp only [step, record]; split
    · cases h : s.phase <;> cases r : ev.report <;> simp_all [spent, observe]
    · exact used

theorem step_tenure_monotone (s : State) (e : Event) :
    s.tenure ≤ (step s e).tenure := by
  cases e <;> simp only [step, handoff, dispatch, revoke, record] <;> split <;> simp

theorem replay_tenure_monotone (s : State) (es : List Event) :
    s.tenure ≤ (replay s es).tenure := by
  induction es generalizing s with
  | nil => exact Nat.le_refl _
  | cons e es ih => exact Nat.le_trans (step_tenure_monotone s e) (ih (step s e))

theorem circular_succession_retires_old_grant (s : State) (a : Acceptance)
    (g : Grant) (t now view : Nat) (gate : Bool) (es : List Event)
    (ok : handoffOK s a t = true) (old : g.tenure = s.tenure) :
    let current := replay (handoff s a t) es
    dispatch current g view now gate = current := by
  let current := replay (handoff s a t) es
  have inc : (handoff s a t).tenure = s.tenure + 1 := by simp [handoff, ok]
  have mono := replay_tenure_monotone (handoff s a t) es
  have retired : g.tenure ≠ current.tenure := by
    change (handoff s a t).tenure ≤ current.tenure at mono
    omega
  simp [current, dispatch, dispatchOK, bindingOK, retired]

theorem replay_preserves_obligations (s : State) (es : List Event) :
    obligations (replay s es) = obligations s := by
  induction es generalizing s with
  | nil => rfl
  | cons e es ih =>
    exact (ih (step s e)).trans (step_preserves_obligations s e)

theorem replay_preserves_spent (s : State) (es : List Event) (used : spent s = true) :
    spent (replay s es) = true := by
  induction es generalizing s with
  | nil => exact used
  | cons e es ih => exact ih (step s e) (step_preserves_spent s e used)

theorem resume (s : State) (a b : List Event) :
    replay (replay s a) b = replay s (a ++ b) := by
  simp [replay, List.foldl_append]

/-- Full structural checkpoint; no hash collision or omission assumption. -/
def replayKey (s : State) : State := s

theorem replay_key_preserves_successors (s t : State) (es : List Event)
    (same : replayKey s = replayKey t) :
    replay s es = replay t es ∧ (∀ e : Event, step s e = step t e) := by
  change s = t at same
  subst t
  exact ⟨rfl, fun _ => rfl⟩

/-- A lossy key retaining owner and obligations aliases an old tenure with a
later tenure. Prove the mismatch using two valid transfers in the model. -/
private def original : State := ⟨⟨1,7,1⟩,3,73,1,0,7,20,10,[⟨41,51,0⟩],.reserved,0⟩
private def outward : Acceptance := ⟨original.scope,1,0,2,original.objections,3,73,10,true⟩
private def inward : Acceptance := ⟨original.scope,2,1,1,original.objections,3,73,10,true⟩
private def returned := handoff (handoff original outward 2) inward 3
private def prior : Grant := ⟨original.scope,3,1,0,7,20,1,10⟩
theorem lossy_key_aliases_different_successors :
    (original.owner, obligations original) = (returned.owner, obligations returned) ∧
    dispatchOK original prior 7 4 true = true ∧ dispatchOK returned prior 7 4 true = false := by
  decide

structure AuditCommitment where
  scope : Scope
  policy : Nat
  manifest : List Nat
  tick : Nat
  deriving DecidableEq, Repr

def auditOK (c candidate : AuditCommitment) (sampled : Nat) (trusted : Bool) : Bool :=
  trusted && decide (c = candidate ∧ c.tick < sampled)

theorem audit_selection_cannot_change_evidence (c candidate : AuditCommitment)
    (sampled : Nat) (trusted : Bool) (ok : auditOK c candidate sampled trusted = true) :
    candidate.manifest = c.manifest ∧ c.tick < sampled := by
  simp only [auditOK, Bool.and_eq_true, decide_eq_true_eq] at ok
  exact ⟨congrArg AuditCommitment.manifest ok.2.1.symm, ok.2.2⟩

theorem missing_responsibility_cannot_close (s : State) (e : Evidence) (now : Nat)
    (missing : s.owner = 0 ∨ s.remedy = 0) : record s e now = s := by
  rcases missing with h | h <;> simp [record, evidenceOK, h]

theorem silence_cannot_close (s : State) (e : Evidence) (now : Nat)
    (unverified : e.verified = false) : record s e now = s := by
  simp [record, evidenceOK, unverified]

#print axioms step_preserves_obligations
#print axioms succession_preserves_open_duty
#print axioms handoff_preserves_objection_manifest
#print axioms incomplete_handoff_retains_sender
#print axioms stale_authority_cannot_dispatch
#print axioms succession_does_not_revive_authority
#print axioms policy_change_retires_grant
#print axioms admission_requires_accountable_owner_and_remedy
#print axioms admitted_is_spent
#print axioms spent_cannot_dispatch
#print axioms circular_succession_retires_old_grant
#print axioms replay_preserves_obligations
#print axioms replay_preserves_spent
#print axioms resume
#print axioms replay_key_preserves_successors
#print axioms lossy_key_aliases_different_successors
#print axioms audit_selection_cannot_change_evidence
#print axioms missing_responsibility_cannot_close
#print axioms silence_cannot_close
end AccountableSuccession
