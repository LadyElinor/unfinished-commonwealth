"""Advisory correction audit. No output authorizes treatment, funding, or withdrawal of care."""
from dataclasses import dataclass
from itertools import product

@dataclass(frozen=True)
class Use:
    """A versioned material use. Dependencies refer to exact version IDs."""
    key: str
    parents: tuple[str, ...] = ()
    recipients: tuple[str, ...] = ()
    ancestry_known: bool = True
    recipients_known: bool = True
    independently_reconsidered: bool = False
    acknowledged: tuple[str, ...] = ()
    challenge_open: bool = False

def review_ready(ancestry: bool, reconsidered: bool, delivered: bool, challenge_open: bool) -> bool:
    if any(type(x) is not bool for x in (ancestry, reconsidered, delivered, challenge_open)):
        raise ValueError("explicit assessed Boolean flags required")
    return ancestry and reconsidered and delivered and not challenge_open

def impacted(uses: tuple[Use, ...], withdrawn: frozenset[str]) -> frozenset[str]:
    """Transitive closure of declared material dependencies; cycles terminate."""
    ids = {u.key for u in uses}
    if len(ids) != len(uses) or not withdrawn <= ids:
        raise ValueError("duplicate use or unknown withdrawn version")
    if any(not set(u.parents) <= ids for u in uses):
        raise ValueError("unresolved dependency: no clearance")
    affected = set(withdrawn)
    while True:
        extended = affected | {u.key for u in uses if affected.intersection(u.parents)}
        if affected == extended:
            return frozenset(affected)
        affected = extended

def outstanding(uses: tuple[Use, ...], withdrawn: frozenset[str]) -> frozenset[str]:
    """Unknown ancestry remains open. Receipt IDs must be bound to this correction in input."""
    affected = impacted(uses, withdrawn)
    return frozenset(
        u.key for u in uses
        if not u.ancestry_known or (u.key in affected and not review_ready(
            u.ancestry_known, u.independently_reconsidered,
            u.recipients_known and set(u.recipients) <= set(u.acknowledged), u.challenge_open))
    )

def independent_roots(origins: tuple[str | None, ...]) -> int:
    """A missing origin is not an independent root; copies of one root count once."""
    return len({x for x in origins if x is not None and x.strip()})

def benefit_ready(prior: bool, person_outcome: bool, harms_examined: bool, independent: bool) -> bool:
    """A surrogate change alone cannot establish a patient benefit claim."""
    if any(type(x) is not bool for x in (prior, person_outcome, harms_examined, independent)):
        raise ValueError("explicit assessed Boolean flags required")
    return prior and person_outcome and harms_examined and independent

def screening_ready(exact_match: bool, bytes_preserved: bool, context_reviewed: bool,
                    independently_reproduced: bool, legitimate_explanation: bool) -> bool:
    """Eligibility for discrepancy review, never intent, misconduct or sanction."""
    if any(type(x) is not bool for x in (exact_match, bytes_preserved, context_reviewed,
                                          independently_reproduced, legitimate_explanation)):
        raise ValueError("explicit assessed Boolean flags required")
    return exact_match and bytes_preserved and context_reviewed and independently_reproduced and not legitimate_explanation

def cases():
    for args in product((False, True), repeat=4):
        yield "reviewReady", args, review_ready(*args)
        yield "benefitReady", args, benefit_ready(*args)
    for args in product((False, True), repeat=5):
        yield "screeningReady", args, screening_ready(*args)

if __name__ == "__main__":
    import sys
    if "--lean" in sys.argv:
        print("open ScientificCorrection")
        for name, args, expected in cases():
            print(f"example : {name} {' '.join(str(a).lower() for a in args)} = {str(expected).lower()} := by decide")
    else:
        print(f"{len(list(cases()))} exhaustive Boolean combinations")
