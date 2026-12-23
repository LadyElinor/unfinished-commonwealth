import Std
set_option autoImplicit false
namespace Commonwealth.Roster

abbrev Register := Nat → Prop
def observed (office actual : Register) (i : Nat) := office i ∧ actual i
def standing (office independent : Register) (i : Nat) := office i ∨ independent i
def covered (actual evidence : Register) := ∀ i, actual i → evidence i

theorem absence_does_not_establish_nonoccurrence (office : Register) (i : Nat)
    (missing : ¬ office i) : ∃ a b : Register,
    observed office a = observed office b ∧ a i ∧ ¬ b i := by
  refine ⟨fun j => j = i, fun _ => False, ?_, rfl, id⟩
  funext j
  apply propext
  constructor
  · rintro ⟨h, rfl⟩
    exact (missing h).elim
  · exact fun h => h.2.elim

theorem roster_control_limits_assurance (office : Register) (i : Nat)
    (missing : ¬ office i) :
    ¬ ∃ decideAll : Register → Prop, ∀ a, decideAll (observed office a) ↔ a i := by
  obtain ⟨a,b,eq,yes,no⟩ := absence_does_not_establish_nonoccurrence office i missing
  rintro ⟨d,h⟩
  have ha := (h a).mpr yes
  rw [eq] at ha
  exact no ((h b).mp ha)

theorem excluded_person_preserves_standing (office independent : Register) (i : Nat)
    (h : independent i) : standing office independent i := Or.inr h

def outstanding (office independent repaired : Register) (i : Nat) :=
  standing office independent i ∧ ¬ repaired i

theorem missing_observation_does_not_reduce_obligation (before after independent repaired : Register)
    (i : Nat) (backed : independent i) (h : outstanding before independent repaired i) :
    outstanding after independent repaired i := ⟨Or.inr backed, h.2⟩

/-- Whole-population assurance requires a sound external witness for omissions. -/
def cleared (actual office independent reviewed : Register) :=
  (∀ i, actual i → ¬ office i → independent i) ∧
  covered (standing office independent) reviewed

theorem independent_coverage_required_for_clearance (a o w r : Register)
    (h : cleared a o w r) : covered a r := by
  intro i hi
  apply h.2 i
  by_cases ho : o i
  · exact Or.inl ho
  · exact Or.inr (h.1 i hi ho)

end Commonwealth.Roster
