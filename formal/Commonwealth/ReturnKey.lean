namespace ReturnKey

/-- Each right includes its resource, operation and duration. -/
structure Plan where
  rights : Nat → Prop
  adequate : Prop
  authorized : Prop

structure Review where
  now : Nat
  expiry : Nat
  surrendered : Bool
  complete : Prop
  listed : Plan → Prop
  owed : Nat → Prop

def Narrower (a b : Plan) : Prop :=
  (∀ k, a.rights k → b.rights k) ∧ ∃ k, b.rights k ∧ ¬ a.rights k

def Eligible (r : Review) (a : Plan) : Prop :=
  r.listed a ∧ a.adequate ∧ a.authorized

def Permits (r : Review) (a : Plan) : Prop :=
  r.surrendered = false ∧ r.now < r.expiry ∧ r.complete ∧ Eligible r a ∧
    ∀ b, Eligible r b → ¬ Narrower b a

def handBack (r : Review) : Review := { r with surrendered := true }

theorem rejectExcess {r : Review} {a b : Plan}
    (hb : Eligible r b) (h : Narrower b a) : ¬ Permits r a :=
  fun p => p.2.2.2.2 b hb h

theorem expired {r : Review} (a : Plan) (h : r.expiry ≤ r.now) : ¬ Permits r a :=
  fun p => Nat.not_lt_of_ge h p.2.1

theorem closed (r : Review) (a : Plan) : ¬ Permits (handBack r) a := by
  intro p
  have h : true = false := p.1
  cases h

theorem retained (r : Review) (k : Nat) : (handBack r).owed k ↔ r.owed k := Iff.rfl

theorem dutyCannotGrant (r : Review) (a : Plan) (more : Nat → Prop) :
    Permits { r with owed := more } a ↔ Permits r a := Iff.rfl

theorem idempotent (r : Review) : handBack (handBack r) = handBack r := rfl

/-- A real positive case rules out an always-refuse interpretation. -/
def visit : Plan := ⟨fun n => n = 0, True, True⟩
def key : Plan := ⟨fun n => n = 0 ∨ n = 1, True, True⟩
def day : Review := ⟨4, 5, false, True, fun p => p = visit ∨ p = key, fun n => n = 7⟩

example : ¬ Permits day key := by
  apply rejectExcess (b := visit)
  · exact ⟨Or.inl rfl, trivial, trivial⟩
  · exact ⟨fun _ h => Or.inl h, 1, Or.inr rfl, by change ¬ (1 : Nat) = 0; decide⟩

example : Permits day visit := by
  refine ⟨rfl, by decide, trivial, ⟨Or.inl rfl, trivial, trivial⟩, ?_⟩
  intro b hb hn
  obtain ⟨k, hk, absent⟩ := hn.2
  have choices : b = visit ∨ b = key := hb.1
  cases choices with
  | inl h => subst b; exact absent hk
  | inr h =>
    subst b
    exact absent (Or.inl hk)

end ReturnKey
