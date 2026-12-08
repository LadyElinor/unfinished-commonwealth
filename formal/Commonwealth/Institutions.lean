import Commonwealth.Workshop

namespace Commonwealth

namespace Study
inductive Contract where
  | validMean | slotYield
  deriving DecidableEq, Repr

def reference : Contract → List Reading → Option Std.Internal.Rat
  | .validMean => mean .qualityStream
  | .slotYield => mean .zeroFill

def twins : List Reading := [.valid 10, .missing, .valid 20]

theorem same_rows_different_answers :
    reference .validMean twins = some (Std.Internal.mkRat 15 1) ∧
    reference .slotYield twins = some (Std.Internal.mkRat 10 1) := by decide

/-- Even an arbitrary deterministic row-only policy cannot satisfy both contracts. -/
theorem rows_alone_insufficient (f : List Reading → Option Std.Internal.Rat) :
    ¬ (f twins = reference .validMean twins ∧ f twins = reference .slotYield twins) := by
  intro ⟨h₁, h₂⟩
  exact (by decide : reference .validMean twins ≠ reference .slotYield twins) (h₁.symm.trans h₂)

theorem missing_data_boundary :
    reference .validMean [.missing] = none ∧
    reference .slotYield [.missing] = some (Std.Internal.mkRat 0 1) ∧
    reference .slotYield [] = none := by decide
end Study

namespace Procedure
structure Notice where
  material : Nat
  respondBy : Nat
  deriving Repr, DecidableEq

/-- Digest equality is abstracted as equality of material IDs. Replies refer to
    this notice only; the two booleans are derived from its response records. -/
def responseReady (n : Option Notice) (currentMaterial tick : Nat) (worker neighbor : Bool) : Bool :=
  match n with
  | none => false
  | some notice =>
    notice.material == currentMaterial && (tick > notice.respondBy || (worker && neighbor))

def serve (remaining tick material : Nat) (previous : Option Notice) : Option Notice :=
  if remaining ≥ 3 && !previous.any (·.material == material)
  then some ⟨material, tick + 2⟩ else none

theorem new_material_requires_renewed_notice (n : Notice) (m t : Nat) (w p : Bool)
    (h : n.material ≠ m) : responseReady (some n) m t w p = false := by
  simp [responseReady, h]

theorem no_truncated_service (remaining t m : Nat) (old : Option Notice) (h : remaining < 3) :
    serve remaining t m old = none := by simp [serve, Nat.not_le.mpr h]

theorem deadline_is_inclusive (m t : Nat) :
    responseReady (some ⟨m,t⟩) m t true false = false ∧
    responseReady (some ⟨m,t⟩) m (t+1) true false = true := by simp [responseReady]
end Procedure

namespace Assembly
structure Tally where
  seats : Nat
  yes : Nat
  no : Nat
  abstain : Nat
  deriving Repr, DecidableEq

def quorum (v : Tally) : Bool := 2 * (v.yes + v.no + v.abstain) > v.seats

/-- Special covers either an amendment or a veto override. Inputs are counts
    from a frozen chamber roll after unique-seat filtering in Python. -/
def passes (special : Bool) (v : Tally) : Bool :=
  quorum v && (if special then 3*v.yes ≥ 2*v.seats else v.yes > v.no)

inductive Ratification where
  | pending | failed | awaiting
  deriving Repr, DecidableEq

def ratify (members yes no : Nat) : Ratification :=
  if 4*yes ≥ 3*members then .pending
  else if 4*(members-no) < 3*members then .failed else .awaiting

theorem passage_requires_quorum (special : Bool) (v : Tally) (h : passes special v = true) :
    quorum v = true := (Bool.and_eq_true_iff.mp h).1

theorem one_chamber_two_standards :
    passes false ⟨5, 2, 1, 0⟩ = true ∧ passes true ⟨5, 2, 1, 0⟩ = false := by decide

theorem absence_is_not_a_no :
    ratify 4 2 0 = .awaiting ∧ ratify 4 2 2 = .failed ∧ ratify 4 3 0 = .pending := by decide
end Assembly

namespace Authority
structure Mandate where
  scope : Nat
  validFrom : Nat
  validUntil : Nat
  revokedAt : Option Nat
  deriving Repr, DecidableEq

def active (m : Option Mandate) (request slot : Nat) (revoked : Bool) : Bool :=
  match m with
  | none => false
  | some d => !revoked && d.scope == request && d.validFrom ≤ slot && slot ≤ d.validUntil &&
      d.revokedAt.all (slot < ·)

/-- An active delegation includes both endpoints of its term. A recorded
revocation cuts it off at the beginning of its own slot. -/
theorem active_iff_in_window (d : Mandate) (request slot : Nat) (revoked : Bool) :
    active (some d) request slot revoked = true ↔
      revoked = false ∧ d.scope = request ∧ d.validFrom ≤ slot ∧ slot ≤ d.validUntil ∧
      (∀ t ∈ d.revokedAt, slot < t) := by
  cases h : d.revokedAt <;> simp [active, h, Bool.and_eq_true, and_assoc]

theorem revocation_ends_mandate (d : Option Mandate) (request slot : Nat) :
    active d request slot true = false := by cases d <;> simp [active]

theorem mandate_end_is_inclusive (scope endSlot : Nat) :
    active (some ⟨scope,0,endSlot,none⟩) scope endSlot false = true ∧
    active (some ⟨scope,0,endSlot,none⟩) scope (endSlot+1) false = false := by simp [active]

theorem recorded_revocation_excludes_its_own_slot (d : Mandate) (r t : Nat) :
    active (some {d with revokedAt := some t}) r t false = false := by simp [active]
end Authority
end Commonwealth
