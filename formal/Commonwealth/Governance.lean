import Std
set_option autoImplicit false

namespace Governance

-- Order by restrictiveness. The stop condition is binding in this policy.
def proceed : Nat := 0
def review : Nat := 1
def halt : Nat := 2

structure Findings where
  decision : Nat
  receipt : Nat
  hazards : List Nat
  dissent : List Nat
  disputed : Bool
  suspended : Bool
  score : Nat -- hundredths, no rounding of a real-valued input implied
  deriving DecidableEq, Repr

structure Checks where
  localValid : Bool
  invariants : List Bool
  reportValid : Bool
  bound : Bool
  adapterOK : Bool
  deriving DecidableEq, Repr

def close (c : Checks) : Bool :=
  c.localValid && !c.invariants.isEmpty && c.invariants.all id &&
  c.reportValid && c.bound && c.adapterOK

def floor (f : Findings) : Nat :=
  if f.suspended || f.score > 70 then halt
  else if f.disputed || !f.dissent.isEmpty || f.hazards.length >= 3 || f.score == 70 then review
  else proceed

inductive Origin where
  | selfReport | independent | mock
  deriving DecidableEq, Repr

structure Evidence where
  origin : Origin
  copies : Nat
  deriving DecidableEq, Repr

def corroborated (xs : List Evidence) : Bool :=
  xs.any (fun e => e.origin == .independent)

structure Input where
  findings : Findings
  checks : Checks
  sources : List Evidence
  simulated : Bool
  gates : List Nat
  deriving DecidableEq, Repr

def guardLevel (i : Input) : Nat :=
  if !i.simulated && close i.checks && corroborated i.sources then proceed else review

def decideLevel (i : Input) : Nat :=
  i.gates.foldl max (max (floor i.findings) (guardLevel i))

private theorem monotone (gs : List Nat) (n : Nat) : n ≤ gs.foldl max n := by
  induction gs generalizing n with
  | nil => exact Nat.le_refl _
  | cons x xs ih => exact Nat.le_trans (Nat.le_max_left n x) (ih _)

theorem integration_cannot_weaken_protection (i : Input) (extra : List Nat) :
    decideLevel i ≤ decideLevel { i with gates := i.gates ++ extra } := by
  simp only [decideLevel, List.foldl_append]
  exact monotone _ _

theorem mock_cannot_confer_real_authority (i : Input) (h : i.simulated = true) :
    review ≤ decideLevel i := by
  have g : guardLevel i = review := by simp [guardLevel,h]
  unfold decideLevel
  rw [g]
  exact Nat.le_trans (Nat.le_max_right _ _) (monotone _ _)

theorem suspension_survives_translation (i : Input) (h : i.findings.suspended = true) :
    halt ≤ decideLevel i := by
  have v : floor i.findings = halt := by simp [floor,h]
  unfold decideLevel
  rw [v]
  exact Nat.le_trans (Nat.le_max_left _ _) (monotone _ _)

def handoff (i : Input) (incoming : List Nat) : Input :=
  { i with gates := i.gates ++ incoming }

theorem minority_report_survives_handoff (i : Input) (incoming : List Nat)
    (w : Nat) (h : w ∈ i.findings.dissent) :
    w ∈ (handoff i incoming).findings.dissent ∧ review ≤ decideLevel (handoff i incoming) := by
  have d : i.findings.dissent.isEmpty = false := by
    cases e : i.findings.dissent <;> simp_all
  have b : review ≤ floor i.findings := by
    simp [floor, d, review, halt]
    split <;> decide
  exact ⟨h, Nat.le_trans (Nat.le_trans b (Nat.le_max_left _ _)) (monotone _ _)⟩

theorem failed_validation_precludes_closure (c : Checks)
    (bad : c.localValid = false ∨ false ∈ c.invariants ∨ c.invariants = [] ∨
           c.reportValid = false ∨ c.bound = false ∨ c.adapterOK = false) :
    close c = false := by
  have aux : false ∈ c.invariants → c.invariants.all id = false := by
    intro h
    cases e : c.invariants.all id
    · rfl
    · have a := List.all_eq_true.mp e false h
      contradiction
  rcases bad with h|h|h|h|h|h <;> simp_all [close]

-- After parsing the wire format, reject loss or substitution against a trusted original.
def translate (original : Findings) (version : Nat) (candidate : Option Findings) : Option Findings :=
  if version == 1 && candidate == some original then candidate else none

theorem receipt_translation_preserves_meaning (o f : Findings) (version : Nat)
    (candidate : Option Findings) (ok : translate o version candidate = some f) :
    version = 1 ∧ f = o := by
  unfold translate at ok
  split at ok <;> simp_all

theorem self_attestation_is_not_corroboration (xs : List Evidence) (n : Nat) :
    corroborated (xs ++ [⟨.selfReport,n⟩]) = corroborated xs := by
  simp [corroborated]

structure Event where
  policy : Nat
  input : Input
  result : Nat

def record (i : Input) : Event := ⟨1, i, decideLevel i⟩
def replay (e : Event) : Option Nat :=
  let recomputed := decideLevel e.input
  if e.policy == 1 && recomputed == e.result then some recomputed else none

theorem replay_preserves_disposition (xs : List Input) :
    ((xs.map record).map replay) = xs.map (fun i => some (decideLevel i)) := by
  induction xs with
  | nil => rfl
  | cons i is ih => simp only [List.map_cons, ih]; simp [replay, record]

end Governance
#print axioms Governance.integration_cannot_weaken_protection
#print axioms Governance.mock_cannot_confer_real_authority
#print axioms Governance.suspension_survives_translation
#print axioms Governance.minority_report_survives_handoff
#print axioms Governance.failed_validation_precludes_closure
#print axioms Governance.receipt_translation_preserves_meaning
#print axioms Governance.self_attestation_is_not_corroboration
#print axioms Governance.replay_preserves_disposition

namespace Governance

-- Typed wire tokens, after JSON tokenization. Exact shape rejects missing,
-- duplicated and reordered fields. Key order is canonicalized by the sender.
inductive Field where
  | version (n : Nat)
  | caseId (n : Nat)
  | source (n : Nat)
  | stay (b : Bool)
  | objections (ids : List Nat)
  deriving DecidableEq, Repr

structure Notice where
  caseId : Nat
  source : Nat
  stay : Bool
  objections : List Nat
  deriving DecidableEq, Repr

def encodeNotice (n : Notice) : List Field :=
  [.version 1, .caseId n.caseId, .source n.source, .stay n.stay, .objections n.objections]

def decodeNotice : List Field → Option Notice
  | [.version 1, .caseId i, .source s, .stay b, .objections ds] => some ⟨i,s,b,ds⟩
  | _ => none

def acceptNotice (original : Notice) (wire : List Field) : Option Notice :=
  if wire = encodeNotice original then decodeNotice wire else none

theorem notice_roundtrip (n : Notice) : acceptNotice n (encodeNotice n) = some n := by
  simp [acceptNotice, encodeNotice, decodeNotice]

theorem translation_loss_rejected (n : Notice) (w : List Field)
    (lost : decodeNotice w ≠ some n) : acceptNotice n w = none := by
  unfold acceptNotice
  split
  · subst w
    exact False.elim (lost rfl)
  · rfl

theorem translated_stay_preserved (n m : Notice) (w : List Field)
    (h : acceptNotice n w = some m) (stop : n.stay = true) :
    m.stay = true ∧ m.objections = n.objections := by
  unfold acceptNotice at h
  split at h
  · subst w
    simp [encodeNotice, decodeNotice] at h
    subst m
    exact ⟨stop,rfl⟩
  · contradiction

-- A consequential proposal uses a key in one atomic reservation domain.
structure Request where
  key : Nat
  guarded : Nat
  verified : Bool
  approved : Bool
  bound : Bool
  deriving Repr

def authorized (r : Request) : Bool :=
  r.guarded == proceed && r.verified && r.approved && r.bound && r.key != 0

inductive Outcome where
  | deferred | reserved | duplicate
  deriving DecidableEq, Repr

abbrev Registry := List Nat

def attempt (s : Registry) (r : Request) : Outcome × Registry :=
  if authorized r then
    if r.key ∈ s then (.duplicate, s) else (.reserved, r.key :: s)
  else (.deferred, s)

theorem reservation_requires_final_authorization (s : Registry) (r : Request)
    (ok : (attempt s r).1 = .reserved) :
    r.guarded = proceed ∧ r.verified = true ∧ r.approved = true ∧ r.bound = true ∧ r.key ≠ 0 := by
  have a : authorized r = true := by
    cases h : authorized r
    · simp [attempt,h] at ok
    · rfl
  simp [authorized] at a
  exact ⟨a.1.1.1.1,a.1.1.1.2,a.1.1.2,a.1.2,a.2⟩

theorem denied_preserves_key (s : Registry) (r : Request) (deny : authorized r = false) :
    attempt s r = (.deferred, s) := by simp [attempt,deny]

theorem attempt_retains (s : Registry) (r : Request) (k : Nat) (h : k ∈ s) :
    k ∈ (attempt s r).2 := by
  cases a : authorized r <;> by_cases b : r.key ∈ s <;> simp [attempt,a,b,h]

def advance (s : Registry) (rs : List Request) : Registry :=
  rs.foldl (fun a r => (attempt a r).2) s

theorem advance_retains (rs : List Request) (s : Registry) (k : Nat) (h : k ∈ s) :
    k ∈ advance s rs := by
  induction rs generalizing s with
  | nil => exact h
  | cons r rs ih => exact ih _ (attempt_retains _ r k h)

theorem reservation_unique (s : Registry) (r next : Request) (between : List Request)
    (first : (attempt s r).1 = .reserved) (same : next.key = r.key) :
    (attempt (advance (attempt s r).2 between) next).1 ≠ .reserved := by
  have taken : r.key ∈ (attempt s r).2 := by
    cases a : authorized r <;> by_cases b : r.key ∈ s <;> simp [attempt,a,b] at first ⊢
  have kept := advance_retains between _ _ taken
  rw [attempt]
  split
  · rw [if_pos (show next.key ∈ _ by rw [same]; exact kept)]
    simp
  · simp

-- The historical snapshot is distinct from the current registry.
def audit (live historical : Registry) (r : Request) (logged : Outcome) : Bool × Registry :=
  ((attempt historical r).1 == logged, live)

theorem replay_spends_nothing (live old : Registry) (r : Request) (o : Outcome) :
    (audit live old r o).2 = live := rfl

theorem replay_detects_substitution (live old : Registry) (r : Request) (o : Outcome)
    (bad : (attempt old r).1 ≠ o) : (audit live old r o).1 = false := by
  simp [audit, bad]

end Governance
#print axioms Governance.notice_roundtrip
#print axioms Governance.translation_loss_rejected
#print axioms Governance.translated_stay_preserved
#print axioms Governance.reservation_requires_final_authorization
#print axioms Governance.denied_preserves_key
#print axioms Governance.attempt_retains
#print axioms Governance.advance_retains
#print axioms Governance.reservation_unique
#print axioms Governance.replay_spends_nothing
#print axioms Governance.replay_detects_substitution
