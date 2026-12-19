import Std
set_option autoImplicit false
namespace Commonwealth.FrontierWarrant

/-- Opaque identifiers for the exact subject of an evaluation. -/
structure Target where
  revision : Nat
  artifact : Nat
  policy : Nat
  context : Nat
  capabilities : List Nat
  deriving DecidableEq, Repr

structure Review where
  target : Target
  developer : Nat
  assessor : Nat
  authority : Nat
  checked : Nat
  expires : Nat
  epoch : Nat
  tested : List Nat
  benchmark : Prop
  originalEvidence : Prop
  independent : Prop
  publishAdverse : Prop
  interruptionTested : Prop
  protectedObjection : Prop
  currentAuthority : Prop

structure Live where
  target : Target
  now : Nat
  epoch : Nat
  incidentOpen : Prop
  stay : Prop
  objectionOpen : Prop

/-- A local necessary screen, not a proof of safety or a grant of authority. -/
def Eligible (r : Review) (s : Live) : Prop :=
  r.target = s.target ∧ r.developer ≠ r.assessor ∧
  r.developer ≠ r.authority ∧ r.assessor ≠ r.authority ∧
  r.checked ≤ s.now ∧ s.now < r.expires ∧ r.epoch = s.epoch ∧
  s.target.capabilities ≠ [] ∧
  (∀ c ∈ s.target.capabilities, c ∈ r.tested) ∧
  r.benchmark ∧ r.originalEvidence ∧ r.independent ∧ r.publishAdverse ∧
  r.interruptionTested ∧ r.protectedObjection ∧ r.currentAuthority ∧
  ¬ s.incidentOpen ∧ ¬ s.stay ∧ ¬ s.objectionOpen

theorem changed_target_blocks (r : Review) (s : Live)
    (changed : r.target ≠ s.target) : ¬ Eligible r s := by
  intro ok
  exact changed ok.1

theorem assessor_cannot_be_developer (r : Review) (s : Live)
    (same : r.developer = r.assessor) : ¬ Eligible r s := by
  intro ok
  exact ok.2.1 same

theorem fresh_epoch_required (r : Review) (s : Live)
    (changed : r.epoch ≠ s.epoch) : ¬ Eligible r s := by
  intro ok
  exact changed ok.2.2.2.2.2.2.1

theorem expired_blocks (r : Review) (s : Live)
    (late : r.expires ≤ s.now) : ¬ Eligible r s := by
  intro ok
  exact (Nat.not_lt_of_ge late) ok.2.2.2.2.2.1

theorem stay_blocks (r : Review) (s : Live) (active : s.stay) :
    ¬ Eligible r s := by
  simp [Eligible, active]

theorem open_incident_blocks (r : Review) (s : Live) (active : s.incidentOpen) :
    ¬ Eligible r s := by
  simp [Eligible, active]

theorem objection_blocks (r : Review) (s : Live) (active : s.objectionOpen) :
    ¬ Eligible r s := by
  simp [Eligible, active]

theorem benchmark_does_not_substitute (r : Review) (s : Live)
    (no : ¬ r.originalEvidence) : ¬ Eligible r s := by
  simp [Eligible, no]

#print axioms changed_target_blocks
#print axioms assessor_cannot_be_developer
#print axioms fresh_epoch_required
#print axioms expired_blocks
#print axioms stay_blocks
#print axioms open_incident_blocks
#print axioms objection_blocks
#print axioms benchmark_does_not_substitute
end Commonwealth.FrontierWarrant
