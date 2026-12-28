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
