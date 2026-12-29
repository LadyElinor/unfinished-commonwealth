import Std

namespace EffectiveAgency

inductive Finding where
  | failed
  | openEvidence
  | supported
  deriving DecidableEq, Repr

/-- The inputs are declared evidence, not verified observations of the world. -/
def gate (items : List (Option Bool)) : Finding :=
  if some false ∈ items then .failed
  else if none ∈ items then .openEvidence
  else .supported

/-- A claim of enlarged agency additionally requires a matched comparison,
    enlarged control, material non-worsening and cohort reconciliation.
    Nothing in this function authorizes transfer or withdrawal of help. -/
def screen (opportunity comparison : List (Option Bool)) : Finding × Finding :=
  (gate opportunity, gate (opportunity ++ comparison))

theorem knownFailure (items : List (Option Bool)) (h : some false ∈ items) :
    gate items = .failed := by simp [gate, h]

theorem unresolved (items : List (Option Bool)) (h : none ∈ items)
    (hf : some false ∉ items) : gate items = .openEvidence := by
  simp [gate, h, hf]

theorem supportedIff (items : List (Option Bool)) :
    gate items = .supported ↔ some false ∉ items ∧ none ∉ items := by
  by_cases hf : some false ∈ items <;> by_cases hu : none ∈ items <;>
    simp [gate, hf, hu]

theorem enlargementRequiresOpportunity (o c : List (Option Bool))
    (h : (screen o c).2 = .supported) : (screen o c).1 = .supported := by
  change gate (o ++ c) = .supported at h
  change gate o = .supported
  have hc := (supportedIff (o ++ c)).mp h
  apply (supportedIff o).mpr
  constructor
  · intro ho
    exact hc.1 (List.mem_append.mpr (Or.inl ho))
  · intro ho
    exact hc.2 (List.mem_append.mpr (Or.inl ho))

theorem comparisonFailure (o c : List (Option Bool)) (h : some false ∈ c) :
    (screen o c).2 = .failed := by
  exact knownFailure (o ++ c) (List.mem_append.mpr (Or.inr h))

/-- Confidence and choice are deliberately not gate inputs. The same observation
    of confidence can coexist with opposed practical-opportunity findings. -/
example : gate [some true, some false] = .failed := by decide
example : gate [some true, some true] = .supported := by decide
example : gate [some true, none] = .openEvidence := by decide

end EffectiveAgency
