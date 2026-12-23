import Std
set_option autoImplicit false

namespace Commonwealth.EffectiveAnswerability

/-- Natural-number work units in a common review window. -/
def backlog (previous generated capacity : Nat) : Nat :=
  previous + generated - capacity

theorem overload_grows (b g c : Nat) (h : c < g) : b < backlog b g c := by
  unfold backlog
  omega

theorem work_not_destroyed (b g c : Nat) :
    backlog b g c + min c (b + g) = b + g := by
  unfold backlog
  omega

theorem overload_not_cleared_by_submission (g c : Nat) (h : c < g) :
    backlog 0 g c > 0 := by
  unfold backlog
  omega

structure Report where
  id : Nat
  epoch : Nat
  payload : Nat
  claim : Nat
  sender : Nat
  received : Nat
  work : Nat
  priority : Nat
  triageVerified : Bool
  root : Option Nat
  domain : Option Nat
  ancestryVerified : Bool
  deriving Repr, DecidableEq

structure Disposition where
  report : Nat
  epoch : Nat
  payload : Nat
  reviewer : Nat
  atTick : Nat
  independent : Bool
  reviewed : Bool
  verified : Bool
  addressed : Bool
  adverse : Bool
  deriving Repr, DecidableEq

def priority (r : Report) : Nat :=
  if r.triageVerified then r.priority else min r.priority 1

theorem unverified_routine_protected (r : Report) (h : r.triageVerified = false) :
    priority r ≤ 1 := by simp [priority, h] <;> omega

def qualified (r : Report) (d : Disposition) (now : Nat) : Bool :=
  (d.report == r.id) && (d.epoch == r.epoch) && (d.payload == r.payload) &&
  (d.reviewer != r.sender) && decide (r.received ≤ d.atTick ∧ d.atTick ≤ now) &&
  d.independent && d.reviewed && d.verified

def settled (r : Report) (ds : List Disposition) (now : Nat) : Bool :=
  let valid := ds.filter (fun d => qualified r d now)
  (valid.any (fun d => d.addressed && !d.adverse)) &&
  !(valid.any Disposition.adverse)

theorem submission_not_settlement (r : Report) (now : Nat) :
    settled r [] now = false := rfl

theorem self_review_not_qualified (r : Report) (d : Disposition) (now : Nat)
    (h : d.reviewer = r.sender) : qualified r d now = false := by
  simp [qualified, h]

theorem wrong_epoch_not_qualified (r : Report) (d : Disposition) (now : Nat)
    (h : d.epoch ≠ r.epoch) : qualified r d now = false := by
  simp [qualified, h]

theorem wrong_payload_not_qualified (r : Report) (d : Disposition) (now : Nat)
    (h : d.payload ≠ r.payload) : qualified r d now = false := by
  simp [qualified, h]

theorem adverse_retained (r : Report) (ds : List Disposition) (d : Disposition) (now : Nat)
    (present : d ∈ ds) (q : qualified r d now = true) (a : d.adverse = true) :
    settled r ds now = false := by
  have m : d ∈ ds.filter (fun x => qualified r x now) := List.mem_filter.mpr ⟨present, q⟩
  have yes : (ds.filter (fun x => qualified r x now)).any Disposition.adverse = true :=
    List.any_eq_true.mpr ⟨d, m, a⟩
  simp [settled, yes]

/-- Review planning takes a prefix of the externally prioritized queue. -/
def plan : Nat → List Report → List Report
  | _, [] => []
  | budget, r :: rs =>
    if r.work ≤ budget then r :: plan (budget - r.work) rs else []

def work (rs : List Report) : Nat := (rs.map Report.work).sum

theorem plan_within_capacity (budget : Nat) (rs : List Report) :
    work (plan budget rs) ≤ budget := by
  induction rs generalizing budget with
  | nil => simp [plan, work]
  | cons r rs ih =>
    by_cases h : r.work ≤ budget
    · have rest := ih (budget - r.work)
      simp only [plan, if_pos h, work, List.map_cons, List.sum_cons] at *
      omega
    · simp [plan, h, work]

theorem material_head_not_skipped (budget : Nat) (r : Report) (rs : List Report)
    (h : budget < r.work) : plan budget (r :: rs) = [] := by
  simp [plan, Nat.not_le_of_lt h]

def outstanding (rs : List Report) (ds : List Disposition) (now : Nat) :=
  rs.filter (fun r => !settled r ds now)

theorem unclosed_report_retained (rs : List Report) (ds : List Disposition) (now : Nat)
    (r : Report) (m : r ∈ rs) (h : settled r ds now = false) :
    r ∈ outstanding rs ds now := by
  exact List.mem_filter.mpr ⟨m, by simp [h]⟩

def capacityOK (capacity : Option Nat) (reserved demand : Nat) : Bool :=
  capacity.any (fun c => decide (reserved + demand ≤ c))

def expansionScreen (intake : Bool) (capacity proposed : Option Nat)
    (reserved demand : Nat) (material : Bool) : Bool :=
  intake && proposed.any (fun g => capacityOK capacity reserved (demand + g)) && !material

theorem unknown_capacity_blocks (intake : Bool) (r d : Nat) (m : Bool) :
    expansionScreen intake none (some 0) r d m = false := by simp [expansionScreen, capacityOK]

theorem reserved_work_counts (intake : Bool) (c r d : Nat) (m : Bool)
    (h : c < r + d) : expansionScreen intake (some c) (some 0) r d m = false := by
  simp [expansionScreen, capacityOK, Nat.not_le_of_lt h]

theorem material_blocks (intake : Bool) (c g : Option Nat) (r d : Nat) :
    expansionScreen intake c g r d true = false := by simp [expansionScreen]

theorem unknown_expansion_blocks (intake : Bool) (c : Option Nat) (r d : Nat) (m : Bool) :
    expansionScreen intake c none r d m = false := by simp [expansionScreen]

theorem expansion_work_counts (intake : Bool) (c r d g : Nat) (m : Bool)
    (h : c < r + d + g) : expansionScreen intake (some c) (some g) r d m = false := by
  have no : ¬ r + (d + g) ≤ c := by omega
  simp [expansionScreen, capacityOK, no]

structure Request where
  holder : Nat
  action : Nat
  target : Nat
  epoch : Nat
  deriving Repr, DecidableEq

structure Mandate where
  request : Request
  begins : Nat
  expires : Nat
  verifiedOfficeGrant : Bool
  deriving Repr, DecidableEq

def mandateMatches (r : Request) (m : Mandate) (now epoch : Nat) : Bool :=
  m.verifiedOfficeGrant && decide (m.request = r ∧ r.epoch = epoch ∧
    m.begins ≤ now ∧ now < m.expires)

theorem peer_not_grant (r : Request) (m : Mandate) (now epoch : Nat)
    (h : m.verifiedOfficeGrant = false) : mandateMatches r m now epoch = false := by
  simp [mandateMatches, h]

theorem substituted_scope_blocks (r : Request) (m : Mandate) (now epoch : Nat)
    (h : m.request ≠ r) : mandateMatches r m now epoch = false := by
  simp [mandateMatches, h]

theorem expired_grant_blocks (r : Request) (m : Mandate) (now epoch : Nat)
    (h : m.expires ≤ now) : mandateMatches r m now epoch = false := by
  simp [mandateMatches, Nat.not_lt_of_ge h]

/-- Roots are supplied only after independent provenance checking.  This
    counts distinct root labels, not independent witnesses or claim truth. -/
def roots (claim : Nat) (rs : List Report) : List Nat :=
  (rs.filterMap fun r =>
    if r.claim == claim && r.ancestryVerified && r.domain.isSome then r.root else none).eraseDups

def sample : Report := ⟨1,0,1,1,1,0,1,0,true,some 7,some 9,true⟩

theorem repeated_signal_not_corroboration :
    roots 1 [sample, {sample with id := 2}, {sample with id := 3}] = [7] := by decide

theorem missing_domain_not_counted :
    roots 1 [{sample with domain := none}] = [] := by decide

#print axioms overload_grows
#print axioms work_not_destroyed
#print axioms overload_not_cleared_by_submission
#print axioms unverified_routine_protected
#print axioms submission_not_settlement
#print axioms self_review_not_qualified
#print axioms wrong_epoch_not_qualified
#print axioms wrong_payload_not_qualified
#print axioms adverse_retained
#print axioms plan_within_capacity
#print axioms material_head_not_skipped
#print axioms unclosed_report_retained
#print axioms unknown_capacity_blocks
#print axioms reserved_work_counts
#print axioms material_blocks
#print axioms unknown_expansion_blocks
#print axioms expansion_work_counts
#print axioms peer_not_grant
#print axioms substituted_scope_blocks
#print axioms expired_grant_blocks
#print axioms repeated_signal_not_corroboration
#print axioms missing_domain_not_counted

end Commonwealth.EffectiveAnswerability
