/-! A noncompensatory screen for a claim of inclusive advance.
Inputs summarize independently warranted, population-bound records.
It grants no mandate, determines no eligibility and proves no empirical claim. -/
namespace Inclusion

structure Cohort where
  total : Nat
  observed : Nat
  improved : Nat
  required : Nat
  deriving DecidableEq, Repr

def cohortPass (c : Cohort) : Bool :=
  decide (0 < c.total ∧ c.observed = c.total ∧
    0 < c.required ∧ c.required ≤ c.improved ∧ c.improved ≤ c.total)

structure Assurance where
  frozen : Bool
  identities : Bool
  independent : Bool
  comparable : Bool
  equalRights : Bool
  reliable : Bool
  support : Bool
  answerable : Bool
  deriving DecidableEq, Repr

def protectionsHold (a : Assurance) : Bool :=
  a.equalRights && a.reliable && a.support && a.answerable

def evidenced (a : Assurance) : Bool :=
  a.frozen && a.identities && a.independent && a.comparable

/-- A failure is not a recommendation to withdraw service. -/
def passes (a : Assurance) (cs : List Cohort) : Bool :=
  protectionsHold a && evidenced a && !cs.isEmpty && cs.all cohortPass

theorem rightsCannotBeBought (a : Assurance) (cs : List Cohort)
    (h : a.equalRights = false) : passes a cs = false := by
  simp [passes, protectionsHold, h]

theorem noReliabilitySubstitute (a : Assurance) (cs : List Cohort)
    (h : a.reliable = false) : passes a cs = false := by
  simp [passes, protectionsHold, h]

theorem preserveSupport (a : Assurance) (cs : List Cohort)
    (h : a.support = false) : passes a cs = false := by
  simp [passes, protectionsHold, h]

theorem requireAnswer (a : Assurance) (cs : List Cohort)
    (h : a.answerable = false) : passes a cs = false := by
  simp [passes, protectionsHold, h]

theorem requireIndependence (a : Assurance) (cs : List Cohort)
    (h : a.independent = false) : passes a cs = false := by
  simp [passes, evidenced, h]

theorem missingObservation (c : Cohort) (h : c.observed ≠ c.total) :
    cohortPass c = false := by simp [cohortPass, h]

theorem belowThreshold (c : Cohort) (h : ¬ c.required ≤ c.improved) :
    cohortPass c = false := by simp [cohortPass, h]

theorem noEmptyClaim (a : Assurance) : passes a [] = false := by simp [passes]

theorem firstFailedCohortBlocks (a : Assurance) (c : Cohort) (cs : List Cohort)
    (h : cohortPass c = false) : passes a (c :: cs) = false := by
  simp [passes, h]

def sound : Assurance := ⟨true, true, true, true, true, true, true, true⟩

example : passes sound [⟨10, 10, 1, 6⟩, ⟨10, 10, 10, 6⟩] = false := by decide
example : passes sound [⟨10, 10, 6, 6⟩, ⟨10, 10, 8, 6⟩] = true := by decide
example : passes { sound with support := false } [⟨10, 10, 10, 6⟩] = false := by decide
example : passes sound [⟨10, 9, 9, 6⟩] = false := by decide

end Inclusion
