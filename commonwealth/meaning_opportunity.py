"""Advisory evidence review. No authorization or inference of private meaning."""
from enum import Enum
from itertools import product
import sys

class Evidence(str, Enum):
    unknown = "unknown"
    supported = "supported"
    contradicted = "contradicted"

class Choice(str, Enum):
    unknown = "unknown"
    accepted = "accepted"
    declined = "declined"

U, S, C = Evidence.unknown, Evidence.supported, Evidence.contradicted
B = (False, True)

def provision(usable: Evidence, delivered: Evidence, disputed: bool) -> Evidence:
    if C in (usable, delivered):
        return C
    if usable == delivered == S and not disputed:
        return S
    return U

def exercise(choice: Choice, alternatives: bool, safe_exit: bool, continuity: bool) -> Choice:
    if choice is Choice.declined:
        return choice
    if choice is Choice.accepted and alternatives and safe_exit and continuity:
        return choice
    return Choice.unknown

def report(offered: bool, scope_current: bool, testimony: int | None) -> int | None:
    return testimony if offered and scope_current else None

def survey_loss(matched: bool, answered: Evidence, withheld: Evidence) -> Evidence:
    if matched and answered == S:
        if withheld == C:
            return S
        if withheld == S:
            return C
    return U

def inquiry(optional: bool, consent: bool, prior: bool, necessary: bool,
            proportionate: bool, independent: bool, current: bool) -> bool:
    if optional:
        return consent and current
    return prior and necessary and proportionate and independent and current

def closure(delivery: Evidence, alternate: Evidence, disputed: bool) -> bool:
    return not disputed and S in (delivery, alternate)

def lean_atom(value):
    if isinstance(value, Enum):
        return "." + value.value
    if type(value) is bool:
        return str(value).lower()
    if value is None:
        return "none"
    return f"(some {value})"

def comparisons(module: str):
    print(f"import {module}\nopen MeaningOpportunity")
    families = (
        ("provision", provision, product(Evidence, Evidence, B)),
        ("exercise", exercise, product(Choice, B, B, B)),
        ("report", report, product(B, B, (None, 0, 1, 2))),
        ("surveyLoss", survey_loss, product(B, Evidence, Evidence)),
        ("inquiry", inquiry, product(B, repeat=7)),
        ("closure", closure, product(Evidence, Evidence, B)),
    )
    for name, fn, rows in families:
        for row in rows:
            args = " ".join(map(lean_atom, row))
            print(f"example : {name} {args} = {lean_atom(fn(*row))} := by decide")

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--lean":
        comparisons(sys.argv[2])
    else:
        raise SystemExit("usage: --lean MODULE")
