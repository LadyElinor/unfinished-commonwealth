import Commonwealth.AnswerDispatch
/- Scores may order alternatives. Authority and repair have separate witnesses. -/
namespace Commonwealth.Cooperation
open Commonwealth.AnswerDispatch

structure World where
  unanimous : Bool
  correct : Bool
  justifiedRefusal : Bool
  outsiderLoss : Nat
  benefit : Nat
  mandate : Bool
  protectedRights : Bool
  deriving DecidableEq

def exampleWorld : World := ⟨true, false, false, 1, 100, false, false⟩

theorem cooperation_does_not_imply_beneficence :
    ∃ w : World, w.unanimous = true ∧ w.outsiderLoss > 0 :=
  ⟨exampleWorld, rfl, by decide⟩

/-- For this witness, defection means withholding a promised contribution.
    The order being challenged is separate from the promise. -/
def defects (promised delivered : Nat) : Prop := delivered < promised

theorem dissent_does_not_imply_defection (promised : Nat) :
    ∃ w : World, w.unanimous = false ∧ w.justifiedRefusal = true ∧
      w.protectedRights = true ∧ w.outsiderLoss = 0 ∧ ¬ defects promised promised :=
  ⟨⟨false, true, true, 0, 0, true, true⟩, rfl, rfl, rfl, rfl, Nat.lt_irrefl _⟩

theorem consensus_does_not_imply_truth :
    ∃ a b : World, a.unanimous = true ∧ b.unanimous = true ∧ a.correct ≠ b.correct :=
  ⟨exampleWorld, {exampleWorld with correct := true}, rfl, rfl, by decide⟩

def eligible (w : World) (s : State) : Bool :=
  w.mandate && w.protectedRights && ready s

theorem cooperation_cannot_create_authority (w : World) (s : State)
    (h : w.mandate = false) : eligible {w with unanimous := true} s = false := by
  simp [eligible, h]

theorem silence_cannot_increase_clearance (w : World) (s : State) (o : Opportunity) :
    eligible w {s with opportunity := some {o with accessible := false}} = false := by
  simp [eligible, removing_access_blocks]

/-- Only verified repair credited to this person's loss counts. -/
def owed (w : World) (credited : Nat) := w.outsiderLoss - credited

theorem benefit_cannot_erase_unanswered_harm (w : World) (n r : Nat)
    (h : r < w.outsiderLoss) : 0 < owed {w with benefit := n} r :=
  Nat.sub_pos_of_lt h

theorem outsider_harm_survives_internal_agreement (w : World) (r : Nat) :
    owed {w with unanimous := true} r = owed w r := rfl

inductive EventKind where
  | success (gain : Nat)
  | agreement
  | repair (credited : Nat)

def remaining (debt : Nat) : EventKind → Nat
  | .repair n => debt - n
  | _ => debt

theorem repair_survives_collective_success (debt : Nat) (xs : List EventKind)
    (h : ∀ n, EventKind.repair n ∉ xs) : xs.foldl remaining debt = debt := by
  induction xs with
  | nil => rfl
  | cons e es ih =>
    have rest := ih (fun n hn => h n (List.mem_cons_of_mem _ hn))
    cases e with
    | repair n => exact False.elim (h n (by simp))
    | _ => exact rest
end Commonwealth.Cooperation
