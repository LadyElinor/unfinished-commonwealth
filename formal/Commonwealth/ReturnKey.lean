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

theorem visitPermitted : Permits day visit := by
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

namespace ReturnKey

/-- Plans include their adequacy and authorization. The register is supplied
    independently of the holder. Control includes indirect appointment paths. -/
structure Audit where
  register : Plan → Prop
  holder : Nat → Prop
  discovery : Nat → Prop
  assessment : Nat → Prop
  currentEvidence : Prop
  objectionsResolved : Prop

def Separate (a b : Nat → Prop) : Prop := ∀ n, a n → ¬ b n

structure Independent (d : Audit) : Prop where
  known : (∃ n, d.holder n) ∧ (∃ n, d.discovery n) ∧ (∃ n, d.assessment n)
  inventory : Separate d.holder d.discovery
  fitness : Separate d.holder d.assessment
  distinct : Separate d.discovery d.assessment

/-- A review can only restrict the original grant. -/
structure Continue (d : Audit) (r : Review) (a : Plan) : Prop where
  ordinary : Permits r a
  independent : Independent d
  fresh : d.currentEvidence
  clear : d.objectionsResolved
  agree : ∀ p, d.register p ↔ r.listed p

theorem concealed {d : Audit} {r : Review} {a b : Plan}
    (seen : d.register b) (missing : ¬ r.listed b) : ¬ Continue d r a :=
  fun h => missing ((h.agree b).mp seen)

theorem independentAlternative {d : Audit} {r : Review} {a b : Plan}
    (seen : d.register b) (fit : b.adequate) (lawful : b.authorized)
    (less : Narrower b a) : ¬ Continue d r a :=
  fun h => rejectExcess ⟨(h.agree b).mp seen, fit, lawful⟩ less h.ordinary

/-- Calling every plan with these rights inadequate cannot erase a fit witness. -/
theorem falseInadequacy {d : Audit} {r : Review} {a b : Plan}
    (seen : d.register b) (fit : b.adequate)
    (denial : ∀ c, r.listed c → c.rights = b.rights → ¬ c.adequate) :
    ¬ Continue d r a :=
  fun h => denial b ((h.agree b).mp seen) rfl fit

theorem captured {d : Audit} {r : Review} {a : Plan} {n : Nat}
    (owns : d.holder n) (control : d.discovery n ∨ d.assessment n) :
    ¬ Continue d r a := by
  intro h
  cases control with
  | inl h₁ => exact h.independent.inventory n owns h₁
  | inr h₂ => exact h.independent.fitness n owns h₂

theorem sharedControl {d : Audit} {r : Review} {a : Plan} {n : Nat}
    (x : d.discovery n) (y : d.assessment n) : ¬ Continue d r a :=
  fun h => h.independent.distinct n x y

theorem openObjection {d : Audit} {r : Review} {a : Plan}
    (openCase : ¬ d.objectionsResolved) : ¬ Continue d r a :=
  fun h => openCase h.clear

theorem noRevival (d : Audit) (r : Review) (a : Plan) :
    ¬ Continue d (handBack r) a := fun h => closed r a h.ordinary

theorem stale {d : Audit} {r : Review} {a : Plan}
    (old : ¬ d.currentEvidence) : ¬ Continue d r a := fun h => old h.fresh

def checkedDay : Audit :=
  ⟨day.listed, (· = 0), (· = 1), (· = 2), True, True⟩

example : Continue checkedDay day visit := by
  refine ⟨visitPermitted, ?_, trivial, trivial, fun _ => Iff.rfl⟩
  constructor
  · exact ⟨⟨0, rfl⟩, ⟨1, rfl⟩, ⟨2, rfl⟩⟩
  · intro n h
    change n = 0 at h
    subst n
    change ¬ (0 : Nat) = 1
    decide
  · intro n h
    change n = 0 at h
    subst n
    change ¬ (0 : Nat) = 2
    decide
  · intro n h
    change n = 1 at h
    subst n
    change ¬ (1 : Nat) = 2
    decide

end ReturnKey
