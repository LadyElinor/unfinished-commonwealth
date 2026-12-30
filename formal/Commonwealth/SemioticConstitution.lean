import Commonwealth.OutcomeReview
set_option autoImplicit false

namespace Commonwealth.SemioticConstitution
open DurableDelivery OutcomeReview

/-- key and revision index a fixed person, event and promised outcome.
    Origin attribution, observation and verification are supplied facts. -/
inductive Kind where
  | promise | record | price | measure | receipt
  deriving DecidableEq

structure Item where
  key : Nat
  revision : Nat
  kind : Kind
  verified : Bool

def isReceipt (k n : Nat) (i : Item) : Bool :=
  i.key == k && i.revision == n && decide (i.kind = .receipt) && i.verified

def owed (p : Phase) (k n : Nat) (r : Review) (xs : List Item) : Bool :=
  pending p k n r || !(xs.any (isReceipt k n))

theorem add_sign (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (i : Item) (h : i.kind ≠ .receipt) :
    owed p k n r (i :: xs) = owed p k n r xs := by
  cases i with
  | mk a b kind verified =>
    cases kind <;> simp_all [owed, isReceipt]

theorem paper_only (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : ∀ i ∈ xs, i.kind ≠ .receipt) : owed p k n r xs = true := by
  induction xs with
  | nil => simp [owed]
  | cons i xs ih =>
    rw [add_sign p k n r xs i (h i (by simp))]
    exact ih (fun j hj => h j (List.mem_cons_of_mem _ hj))

theorem missing_repair (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : r.harmOpen = true) : owed p k n r xs = true := by
  simp [owed, pending, h]

theorem objection (p : Phase) (k n : Nat) (r : Review) (xs : List Item)
    (h : r.disputed = true) : owed p k n r xs = true := by
  simp [owed, pending, h]

theorem later_revision (p q : Phase) (k n : Nat) (r : Review) (xs ys : List Item)
    (h : owed p k n r xs = false) : owed q k (n+1) {r with disputed := false} ys = true := by
  have old : pending p k n r = false := by
    cases he : pending p k n r <;> simp_all [owed]
  simp [owed, subsequent_evidence p q k n r old]

def clear : Review := ⟨1,2,true,true,true,true,false,false,true⟩
example : owed .delivered 1 2 clear [⟨1,2,.receipt,true⟩] = false := rfl
example : owed .delivered 1 2 clear [⟨1,1,.receipt,true⟩] = true := rfl
example : owed .delivered 1 2 clear [⟨2,2,.receipt,true⟩] = true := rfl
example : owed .reserved 1 2 clear [⟨1,2,.receipt,true⟩] = true := rfl

#print axioms paper_only
#print axioms missing_repair
#print axioms objection
#print axioms later_revision
end Commonwealth.SemioticConstitution
