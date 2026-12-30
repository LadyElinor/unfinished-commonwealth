"""Advisory check for a single person's receipt. No identities or raw testimony."""
from dataclasses import dataclass
from .outcome_review import Review, pending


@dataclass(frozen=True)
class Claim:
    key: int
    revision: int
    person: str
    event: str
    outcome: str


@dataclass(frozen=True)
class Evidence:
    claim: Claim
    origin: str
    locator: str
    verified: bool


def _token(s):
    return type(s) is str and bool(s) and s.strip() == s


def _valid(c):
    return (type(c) is Claim and all(type(n) is int and n >= 0 for n in (c.key, c.revision))
            and all(_token(t) for t in (c.person, c.event, c.outcome)))


def origins(target, evidence):
    """Distinct attributed origins for this exact claim. Independence is external."""
    if not _valid(target):
        return frozenset()
    return frozenset(e.origin for e in evidence
                     if type(e) is Evidence and e.verified is True and _valid(e.claim)
                     and e.claim == target and _token(e.origin) and _token(e.locator))


def still_owed(phase, target, review: Review | None, evidence):
    """The custodian supplies target and the complete, current review separately."""
    return (not _valid(target) or pending(phase, target.key, target.revision, review)
            or not origins(target, evidence))
