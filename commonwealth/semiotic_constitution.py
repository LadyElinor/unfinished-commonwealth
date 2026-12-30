"""Advisory review of classified evidence for a fixed, externally supplied duty."""
from dataclasses import dataclass
from enum import Enum
from .scoped_receipt import Claim, Evidence, Review, still_owed


class Kind(Enum):
    PROMISE = 'promise'
    RECORD = 'record'
    PRICE = 'price'
    MEASURE = 'measure'
    RECEIPT = 'receipt'


@dataclass(frozen=True)
class Item:
    kind: Kind
    evidence: Evidence


def owed(phase: str, target: Claim, review: Review | None, items) -> bool:
    """Only evidence of receipt can satisfy the receipt requirement.
    The custodian must register contrary material in the review before calling.
    A receipt is evidence of the specified result, not a generic signed form.
    """
    if type(items) not in (tuple, list):
        return True
    receipts = (i.evidence for i in items
                if type(i) is Item and i.kind is Kind.RECEIPT)
    return still_owed(phase, target, review, receipts)


class Question(Enum):
    FORMATION = 'formation'
    NECESSITY = 'necessity'
    BECOMING = 'becoming'


@dataclass(frozen=True)
class Conditions:
    scope: int
    revision: int
    uncontested: bool = False
    influences_disclosed: bool = False
    safe_refusal: bool = False
    reflection_time: bool = False
    independent_outcome: bool = False
    alternatives_restored: bool = False
    unmet_elsewhere: bool = False
    protected_time: bool = False
    usable_alternatives: bool = False
    safe_return: bool = False
    self_direction: bool = False


def supported(scope: int, revision: int, c: Conditions, q: Question) -> bool:
    """Review supporting conditions only. Never grants consent or controls aid."""
    if type(c) is not Conditions or type(q) is not Question:
        return False
    if any(type(k) is not int or k < 0 for k in (scope, revision, c.scope, c.revision)):
        return False
    if (scope, revision) != (c.scope, c.revision) or c.uncontested is not True:
        return False
    if q is Question.FORMATION:
        checks = (c.influences_disclosed, c.safe_refusal, c.reflection_time)
    elif q is Question.NECESSITY:
        checks = (c.independent_outcome, c.alternatives_restored, c.unmet_elsewhere)
    elif q is Question.BECOMING:
        checks = (c.protected_time, c.usable_alternatives, c.safe_return, c.self_direction)
    else:
        return False
    return all(check is True for check in checks)


@dataclass(frozen=True)
class Reflection:
    scope: int
    revision: int
    question: Question
    checked_at: int
    due: int
    source_preserved: bool = False
    method_disclosed: bool = False
    inference_explained: bool = False
    safe_challenge: bool = False
    independent_check: bool = False
    corrections_verified: bool = False


def reliance(scope: int, revision: int, now: int, c: Conditions,
             q: Question, a: Reflection) -> bool:
    """Article XI. Advisory only. A current review cannot discharge a duty."""
    if type(a) is not Reflection or not supported(scope, revision, c, q):
        return False
    if any(type(k) is not int or k < 0
           for k in (now, a.scope, a.revision, a.checked_at, a.due)):
        return False
    if (a.scope, a.revision) != (scope, revision) or a.question is not q:
        return False
    if not a.checked_at <= now < a.due:
        return False
    return all(value is True for value in (
        a.source_preserved, a.method_disclosed, a.inference_explained,
        a.safe_challenge, a.independent_check, a.corrections_verified))
