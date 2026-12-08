import Std

namespace Commonwealth.Corpus
inductive Kind where
  | declaration | heading
  deriving Repr, DecidableEq

structure Locator where
  path : String
  kind : Kind
  name : String
  line : Nat
  deriving Repr, DecidableEq

structure Rule where
  id : String
  source : Locator
  passage : Locator
  deriving Repr, DecidableEq

/-- The generated catalogue comes from Python's AST and Markdown headings.
    Equality includes kind, name, file and line. -/
def resolves (index : List Locator) (r : Rule) : Bool :=
  r.source.kind == .declaration && r.passage.kind == .heading &&
    index.contains r.source && index.contains r.passage

def linked (index : List Locator) (rules : List Rule) : Bool :=
  decide (rules.map Rule.id).Nodup && rules.all (resolves index)

theorem certified_rule_has_source (idx : List Locator) (rules : List Rule)
    (r : Rule) (member : r ∈ rules) (checked : linked idx rules = true) :
    r.source ∈ idx ∧ r.passage ∈ idx := by
  have all := (Bool.and_eq_true_iff.mp checked).2
  have one := List.all_eq_true.mp all r member
  simp [resolves] at one
  exact ⟨one.1.2, one.2⟩
end Commonwealth.Corpus
