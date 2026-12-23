import Std
set_option autoImplicit false
namespace Commonwealth.Truthfulness

/-- A fixed roster of decisions. Only independent exclusions narrow the upper bound.
    Disclosures may concern errors, repetitions or unresolved allegations. -/
structure Audit where
  roster : Nat
  confirmed : Nat
  excluded : Nat
  disclosures : Nat
  consistent : confirmed + excluded ≤ roster

def possible (a : Audit) (n : Nat) : Prop :=
  a.confirmed ≤ n ∧ n ≤ a.roster - a.excluded

theorem disclosure_does_not_identify_incidence (a : Audit)
    (gap : a.confirmed + a.excluded < a.roster) :
    ∃ x y, possible a x ∧ possible a y ∧ x ≠ y := by
  refine ⟨a.confirmed, a.confirmed + 1, ?_⟩
  unfold possible
  omega

structure Account where
  falseStatement : Bool
  heldByOffice : Bool
  speakerKnew : Bool
  intendedToMislead : Bool

theorem falsehood_does_not_establish_intent :
    ∃ a b : Account, a.falseStatement = true ∧ b.falseStatement = true ∧
      a.intendedToMislead ≠ b.intendedToMislead :=
  ⟨⟨true,true,false,false⟩, ⟨true,true,true,true⟩, rfl, rfl, by decide⟩

theorem possession_does_not_establish_knowledge :
    ∃ a b : Account, a.heldByOffice = true ∧ b.heldByOffice = true ∧
      a.speakerKnew ≠ b.speakerKnew :=
  ⟨⟨true,true,false,false⟩, ⟨true,true,true,false⟩, rfl, rfl, by decide⟩

/-- Suppression may remove findings on either side, never shrink the roster. -/
theorem suppression_cannot_improve_trust (a b : Audit)
    (fixed : b.roster = a.roster) (lost : b.confirmed ≤ a.confirmed)
    (missing : b.excluded ≤ a.excluded) (n : Nat) (h : possible a n) :
    possible b n := by
  unfold possible at *
  omega

def mayRelyOnSilence (coverage safe independent retaliation : Bool) :=
  coverage && safe && independent && !retaliation

theorem retaliation_impairs_assurance (c s i : Bool) :
    mayRelyOnSilence c s i true = false := by simp [mayRelyOnSilence]

inductive Event where
  | disclosure
  | correction
  | verifiedRepair (units : Nat)
  deriving DecidableEq

def step (owed : Nat) : Event → Nat
  | .verifiedRepair n => owed - n
  | _ => owed

theorem correction_does_not_erase_harm (owed : Nat) :
    step owed .correction = owed := rfl

theorem disclosure_preserves_responsibility (owed : Nat) (xs : List Event)
    (noRepair : ∀ n, Event.verifiedRepair n ∉ xs) :
    xs.foldl step owed = owed := by
  induction xs with
  | nil => rfl
  | cons e es ih =>
    have rest := ih (fun n h => noRepair n (List.mem_cons_of_mem _ h))
    cases e with
    | verifiedRepair n => exact False.elim (noRepair n (by simp))
    | _ => exact rest

end Commonwealth.Truthfulness
