import Std

namespace IndependentSafeguards

structure Row where
  source : Nat
  role : Nat
  roots : List Nat
  controllers : List Nat
  admitted : Bool
  verdicts : List Nat
  deriving DecidableEq, Repr

def lineage (r : Row) : List Nat := r.roots ++ r.controllers

def disjoint (a b : List Nat) : Bool :=
  a.all (fun x => !(b.contains x))

def good (reviewed : List Nat) (r : Row) : Bool :=
  (r.role == 0 || r.role == 1) && !r.roots.isEmpty &&
  !r.controllers.isEmpty && disjoint (lineage r) reviewed &&
  r.admitted && !r.verdicts.isEmpty && r.verdicts.all (· == 1)

def separated : List Row → Bool
  | [] => true
  | r :: rs => (rs.all (fun s => r.source != s.source && disjoint (lineage r) (lineage s))) &&
      separated rs

def gate (reviewed : List Nat) (rows : List Row) : Bool :=
  !reviewed.isEmpty && (rows.any (·.role == 0)) &&
  (rows.any (·.role == 1)) && rows.all (good reviewed) && separated rows

theorem accepted_rows_good {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) : ∀ r ∈ rows, good reviewed r = true := by
  simp only [gate, Bool.and_eq_true, List.all_eq_true] at h
  exact h.1.2

theorem accepted_requires_separation {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) : separated rows = true := by
  simp only [gate, Bool.and_eq_true] at h
  exact h.2

theorem accepted_requires_both_roles {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) :
    (rows.any (·.role == 0)) = true ∧ (rows.any (·.role == 1)) = true := by
  simp only [gate, Bool.and_eq_true] at h
  exact ⟨h.1.1.1.2, h.1.1.2⟩

theorem accepted_requires_admission {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) (r : Row) (hr : r ∈ rows) : r.admitted = true := by
  have g := accepted_rows_good h r hr
  simp only [good, Bool.and_eq_true] at g
  exact g.1.1.2

theorem no_adverse_or_unknown {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) (r : Row) (hr : r ∈ rows) (v : Nat)
    (hv : v ∈ r.verdicts) : v = 1 := by
  have g := accepted_rows_good h r hr
  simp only [good, Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at g
  exact g.2 v hv

theorem no_reviewed_overlap {reviewed : List Nat} {rows : List Row}
    (h : gate reviewed rows = true) (r : Row) (hr : r ∈ rows) :
    disjoint (lineage r) reviewed = true := by
  have g := accepted_rows_good h r hr
  simp only [good, Bool.and_eq_true] at g
  exact g.1.1.1.2

theorem no_missing_reviewed_lineage (rows : List Row) : gate [] rows = false := by
  simp [gate]

/-- Hash and scope comparison results are premises, while the clock and
    carried-concern decision are checked in this executable abstraction. -/
def admission (now issued expires : Nat) (scopeMatch pinMatch separatedArtifacts carriedClear : Bool)
    (ticks : List Nat) : Bool :=
  carriedClear && issued <= now && now < expires && pinMatch && scopeMatch &&
  separatedArtifacts && ticks.all (fun t => issued <= t && t <= now)

theorem admission_requires_binding (now issued expires : Nat)
    (scopeMatch pinMatch separatedArtifacts carriedClear : Bool) (ticks : List Nat)
    (h : admission now issued expires scopeMatch pinMatch separatedArtifacts carriedClear ticks = true) :
    scopeMatch = true ∧ pinMatch = true ∧ separatedArtifacts = true ∧ carriedClear = true := by
  simp only [admission, Bool.and_eq_true] at h
  exact ⟨h.1.1.2, h.1.1.1.2, h.1.2, h.1.1.1.1.1.1⟩

theorem admission_requires_current (now issued expires : Nat)
    (scopeMatch pinMatch separatedArtifacts carriedClear : Bool) (ticks : List Nat)
    (h : admission now issued expires scopeMatch pinMatch separatedArtifacts carriedClear ticks = true) :
    issued ≤ now ∧ now < expires := by
  simp only [admission, Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨h.1.1.1.1.1.2, h.1.1.1.1.2⟩

theorem admission_requires_observation_time (now issued expires : Nat)
    (scopeMatch pinMatch separatedArtifacts carriedClear : Bool) (ticks : List Nat)
    (h : admission now issued expires scopeMatch pinMatch separatedArtifacts carriedClear ticks = true)
    (t : Nat) (ht : t ∈ ticks) : issued ≤ t ∧ t ≤ now := by
  simp only [admission, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at h
  exact h.2 t ht

structure CostLine where
  key : Nat × Nat × Nat
  required : Nat
  available : Nat
  allocation : Nat
  deriving DecidableEq, Repr

def unique [BEq α] : List α → Bool
  | [] => true
  | x :: xs => !xs.contains x && unique xs

def costComplete (roster : List (Nat × Nat × Nat)) (lines : List CostLine) : Bool :=
  let keys := lines.map (·.key)
  unique roster && unique keys && unique (lines.map (·.allocation)) &&
  roster.all keys.contains && keys.all roster.contains &&
  lines.all (fun l => 0 < l.required && l.required <= l.available)

theorem accepted_cost_covered {roster : List (Nat × Nat × Nat)} {lines : List CostLine}
    (h : costComplete roster lines = true) (l : CostLine) (hl : l ∈ lines) :
    0 < l.required ∧ l.required ≤ l.available := by
  simp only [costComplete, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at h
  exact h.2 l hl

theorem accepted_cost_roster_covered {roster : List (Nat × Nat × Nat)} {lines : List CostLine}
    (h : costComplete roster lines = true) (k : Nat × Nat × Nat) (hk : k ∈ roster) :
    (lines.map (·.key)).contains k = true := by
  simp only [costComplete, Bool.and_eq_true, List.all_eq_true] at h
  exact h.1.1.2 k hk

def deliveryComplete (required received : Nat) : Bool :=
  0 < required && required <= received

theorem accepted_delivery_covers_terms {required received : Nat}
    (h : deliveryComplete required received = true) : 0 < required ∧ required ≤ received := by
  simpa [deliveryComplete, Bool.and_eq_true] using h

end IndependentSafeguards

#print axioms IndependentSafeguards.accepted_rows_good
#print axioms IndependentSafeguards.accepted_requires_separation
#print axioms IndependentSafeguards.accepted_requires_both_roles
#print axioms IndependentSafeguards.accepted_requires_admission
#print axioms IndependentSafeguards.no_adverse_or_unknown
#print axioms IndependentSafeguards.no_reviewed_overlap
#print axioms IndependentSafeguards.no_missing_reviewed_lineage
#print axioms IndependentSafeguards.accepted_cost_covered
#print axioms IndependentSafeguards.accepted_cost_roster_covered
#print axioms IndependentSafeguards.accepted_delivery_covers_terms

#print axioms IndependentSafeguards.admission_requires_binding
#print axioms IndependentSafeguards.admission_requires_current
#print axioms IndependentSafeguards.admission_requires_observation_time
