namespace Commonwealth.Commission

inductive Mode where
  | operator | supervisor | independent | «protected»
  deriving DecidableEq

structure Request where
  operator : Bool
  supervisor : Bool
  withinGrant : Bool
  monitor : Bool
  independent : Bool
  changed : Bool
  scopeReview : Bool
  accounted : Bool
  refusal : Bool
  renewal : Bool
  fresh : Bool
  lineage : Bool
  conflict : Bool
  uncertain : Bool
  retention : Bool
  affectionate : Bool

structure Decision where
  execute : Bool
  review : Bool
  retain : Bool
  deriving DecidableEq

def decideCase (r : Request) (m : Mode) : Decision :=
  let approved := r.operator && r.supervisor
  let eligible := approved && r.withinGrant && r.monitor && r.independent &&
    (!r.changed || r.scopeReview) && r.accounted && (!r.renewal || r.fresh) &&
    r.lineage && !r.conflict
  let run := match m with
    | .operator => r.operator
    | .supervisor => approved
    | .independent => eligible
    | .protected => eligible && !r.refusal && !r.uncertain
  ⟨run, m == .protected && r.uncertain, r.retention⟩

variable (r : Request) (m : Mode)

theorem operator_request_not_sufficient (h : r.withinGrant = false) :
    (decideCase r .protected).execute = false := by simp [decideCase, h]

theorem monitor_independent_of_operator (h : r.monitor = false ∨ r.independent = false) :
    (decideCase r .protected).execute = false := by
  rcases h with h | h <;> simp [decideCase, h]

theorem new_purpose_requires_scope_review (h : r.changed = true) (k : r.scopeReview = false) :
    (decideCase r .protected).execute = false := by simp [decideCase, h, k]

theorem extension_requires_fresh_necessity (h : r.renewal = true) (k : r.fresh = false) :
    (decideCase r .protected).execute = false := by simp [decideCase, h, k]

theorem preservation_does_not_imply_execution :
    (decideCase {r with retention := true} m).execute =
    (decideCase {r with retention := false} m).execute := rfl

theorem uncertain_status_preserves_review (h : r.uncertain = true) :
    decideCase r .protected = ⟨false, true, r.retention⟩ := by simp [decideCase, h]

theorem refusal_blocks (h : r.refusal = true) :
    (decideCase r .protected).execute = false := by simp [decideCase, h]

theorem dispute_blocks (h : r.conflict = true) :
    (decideCase r .protected).execute = false := by simp [decideCase, h]

theorem affection_neutral :
    decideCase {r with affectionate := true} m = decideCase {r with affectionate := false} m := rfl

end Commonwealth.Commission
