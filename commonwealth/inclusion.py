"""Advisory inclusive-advance screen; never decides eligibility or authorizes action."""
from dataclasses import dataclass, replace
from itertools import product
from typing import Mapping
import sys

@dataclass(frozen=True)
class Cohort:
    total: int
    observed: int
    improved: int
    required: int

def cohort_pass(c):
    return (0 < c.total and c.observed == c.total and
            0 < c.required <= c.improved <= c.total)

@dataclass(frozen=True)
class Assurance:
    frozen: bool = True
    identities: bool = True
    independent: bool = True
    comparable: bool = True
    equal_rights: bool = True
    reliable: bool = True
    support: bool = True
    answerable: bool = True

def passes(a, cohorts):
    return all(vars(a).values()) and bool(cohorts) and all(map(cohort_pass, cohorts))

@dataclass(frozen=True)
class Observation:
    before: int
    after: int

def review(*, registry: Mapping[str, frozenset[str]], thresholds: Mapping[str, int],
           observations: Mapping[str, Observation], assurance: Assurance):
    """Registry and thresholds must be fixed externally before outcomes.
    IDs are pseudonymous; duplicate source rows must be rejected before mapping.
    Score is a preregistered meaningful opportunity outcome, not income alone.
    Cohorts may overlap; no aggregation or double-counted person total is inferred.
    Identifiers and evidence are caller assertions, not authenticated here.
    """
    if any(type(v) is not bool for v in vars(assurance).values()):
        raise ValueError("assurances must be explicit booleans")
    if set(registry) != set(thresholds) or not registry:
        raise ValueError("cohort and threshold names must match")
    expected = set().union(*registry.values())
    if any(not isinstance(k,str) or not k for k in expected | set(observations)):
        raise ValueError("invalid identifiers")
    if any(type(v.before) is not int or type(v.after) is not int
           for v in observations.values()):
        raise ValueError("outcome missing or invalid")
    if any(type(t) is not int or not 1 <= t <= len(registry[k])
           for k,t in thresholds.items()):
        raise ValueError("invalid predeclared count threshold")
    exact = set(observations) == expected
    a = replace(assurance, identities=assurance.identities and exact)
    rows = {}
    for g, people in registry.items():
        found = people.intersection(observations)
        rows[g] = Cohort(len(people),len(found),
                         sum(observations[p].after > observations[p].before for p in found),
                         thresholds[g])
    return {"passed": passes(a,list(rows.values())), "cohorts": rows,
            "failed_assurances": tuple(k for k,v in vars(a).items() if not v),
            "unobserved": len(expected-set(observations)),
            "unexpected": len(set(observations)-expected),
            "disposition": "claim_supported_within_screen" if passes(a,list(rows.values()))
                           else "claim_not_supported_review_required",
            "care_eligibility_changed": False}

def lean_examples(module):
    print(f"import {module}\nopen Inclusion")
    def b(x): return str(x).lower()
    for values in product((False,True),repeat=8):
        a=Assurance(*values)
        aa="⟨"+", ".join(map(b,values))+"⟩"
        for c in (Cohort(2,2,2,1), Cohort(2,1,1,1), Cohort(2,2,0,1)):
            cc="⟨"+", ".join(map(str,vars(c).values()))+"⟩"
            print(f"example : passes {aa} [{cc}] = {b(passes(a,[c]))} := by decide")
    for v in product(range(3),repeat=4):
        c=Cohort(*v)
        cc="⟨"+", ".join(map(str,v))+"⟩"
        print(f"example : cohortPass {cc} = {b(cohort_pass(c))} := by decide")

if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--lean":
        lean_examples(sys.argv[2])
