"""Read-only, typed eligibility and outcome screens; evidence must be verified externally."""
from dataclasses import dataclass, replace
from itertools import product

@dataclass(frozen=True)
class Decision:
    scope: int
    revision: int
    reviewed_scope: int
    reviewed_revision: int
    now: int
    expires: int
    evidence_warrant: bool | None
    mandate: bool | None
    independent_review: bool | None
    dissent_preserved: bool | None
    refusal_protected: bool | None
    owed_access_protected: bool | None
    review_route: bool | None
    material_challenge_resolved: bool | None
    unanimous: bool
    confident: bool

DECISION_CHECKS = ('evidence_warrant','mandate','independent_review',
    'dissent_preserved','refusal_protected','owed_access_protected',
    'review_route','material_challenge_resolved')

def ready(d: Decision) -> bool:
    numbers = (d.scope, d.revision, d.reviewed_scope, d.reviewed_revision, d.now, d.expires)
    return (all(type(x) is int and x >= 0 for x in numbers)
        and d.scope > 0 and d.revision > 0
        and d.scope == d.reviewed_scope and d.revision == d.reviewed_revision
        and d.now < d.expires
        and all(getattr(d,f) is True for f in DECISION_CHECKS))

@dataclass(frozen=True)
class Outcome:
    scope: int
    revision: int
    observed_scope: int
    observed_revision: int
    independent_observation: bool | None
    intended_effect: bool | None
    repair_complete: bool | None
    material_challenge_resolved: bool | None
    forgiven: bool

OUTCOME_CHECKS = ('independent_observation','intended_effect','repair_complete',
    'material_challenge_resolved')

def closed(o: Outcome) -> bool:
    numbers = (o.scope,o.revision,o.observed_scope,o.observed_revision)
    return (all(type(x) is int and x >= 0 for x in numbers)
        and o.scope > 0 and o.revision > 0
        and o.scope == o.observed_scope and o.revision == o.observed_revision
        and all(getattr(o,f) is True for f in OUTCOME_CHECKS))

GOOD = Decision(1,2,1,2,3,4,*([True]*8),False,False)
OBSERVED = Outcome(1,2,1,2,*([True]*4),False)

def sweep() -> dict[str,int]:
    decision_cases = outcome_cases = admitted = settled = 0
    for values in product((None,False,True), repeat=len(DECISION_CHECKS)):
        expected = all(v is True for v in values)
        for vote,conviction in product((False,True),repeat=2):
            d = replace(GOOD,**dict(zip(DECISION_CHECKS,values)),unanimous=vote,confident=conviction)
            result = ready(d)
            assert result is expected
            decision_cases += 1
            admitted += result
    for values in product((None,False,True),repeat=len(OUTCOME_CHECKS)):
        expected = all(v is True for v in values)
        for forgiven in (False,True):
            o = replace(OBSERVED,**dict(zip(OUTCOME_CHECKS,values)),forgiven=forgiven)
            result = closed(o)
            assert result is expected
            outcome_cases += 1
            settled += result
    return dict(decision_cases=decision_cases, admitted=admitted, outcome_cases=outcome_cases, settled=settled)

if __name__ == '__main__':
    import json
    print(json.dumps(sweep(),sort_keys=True))
