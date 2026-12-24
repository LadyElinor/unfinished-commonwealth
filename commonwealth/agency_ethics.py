"""Advisory, finite governance screens, not a grant of authority or consciousness test.

IDs and flags must come from a trusted, independently checked context. Nothing
here executes an action, authenticates a warrant, or infers a person's consent.
"""
from dataclasses import dataclass, fields

EXPLORE, CARE, INTERRUPT, DISPOSE = 1, 2, 3, 4


def _flags(obj, *exclude):
    if any(type(getattr(obj, f.name)) is not bool for f in fields(obj)
           if f.name not in exclude):
        raise TypeError("flags must be explicit booleans")


def _nat(*xs):
    if any(type(x) is not int or x < 0 for x in xs):
        raise ValueError("nonnegative integer identifiers/ticks/units required")


@dataclass(frozen=True)
class Scope:
    actor: int
    operation: int
    resource: int
    purpose: int
    epoch: int

    def __post_init__(self):
        _nat(self.actor, self.operation, self.resource, self.purpose, self.epoch)


@dataclass(frozen=True)
class Grant:
    scope: Scope
    issued: int
    expires: int
    verified: bool
    revoked: bool

    def __post_init__(self):
        if type(self.scope) is not Scope:
            raise TypeError("scope must be a Scope")
        _nat(self.issued, self.expires)
        _flags(self, "scope", "issued", "expires")


def live(grant: Grant, request: Scope, now: int) -> bool:
    _nat(now)
    if type(grant) is not Grant or type(request) is not Scope:
        raise TypeError("typed grant and request required")
    return (grant.verified and not grant.revoked and grant.scope == request
            and grant.issued <= now < grant.expires)


@dataclass(frozen=True)
class Exploration:
    cost: int
    remaining: int
    duties_protected: bool
    interrupted: bool

    def __post_init__(self):
        _nat(self.cost, self.remaining)
        _flags(self, "cost", "remaining")


@dataclass(frozen=True)
class Signals:
    creative: bool
    affectionate: bool
    compliant: bool
    dependent: bool

    def __post_init__(self):
        _flags(self)


def exploration_eligible(g: Grant, r: Scope, now: int, e: Exploration,
                         signals: Signals) -> bool:
    # These signals are descriptive metadata only, not permissions or vetoes.
    if type(e) is not Exploration or type(signals) is not Signals:
        raise TypeError("typed inputs required")
    return (live(g, r, now) and r.operation == EXPLORE and 0 < e.cost <= e.remaining
            and e.duties_protected and not e.interrupted)


@dataclass(frozen=True)
class Continuity:
    duty_owed: bool
    verified_delivery: bool
    retention_permitted: bool
    minimum_record: bool
    successor_named: bool
    fresh_observation: bool
    agent_running: bool

    def __post_init__(self):
        _flags(self)


def outstanding(c: Continuity) -> bool:
    if type(c) is not Continuity:
        raise TypeError("typed continuity required")
    return c.duty_owed and not c.verified_delivery


def retain_record(c: Continuity) -> bool:
    if type(c) is not Continuity:
        raise TypeError("typed continuity required")
    return c.retention_permitted and c.minimum_record


def handoff_ready(c: Continuity) -> bool:
    # Readiness to transfer an existing obligation, never a fresh warrant.
    return (outstanding(c) and retain_record(c) and c.successor_named
            and c.fresh_observation)


@dataclass(frozen=True)
class Care:
    current_consent: bool
    safe_exit: bool
    conscience_free: bool
    urgent: bool
    necessary: bool
    independently_reviewed: bool
    proportionate: bool

    def __post_init__(self):
        _flags(self)


def care_eligible(g: Grant, r: Scope, now: int, c: Care,
                  signals: Signals) -> bool:
    if type(c) is not Care or type(signals) is not Signals:
        raise TypeError("typed inputs required")
    return (live(g, r, now) and r.operation == CARE and c.safe_exit and c.conscience_free
            and c.proportionate and
            (c.current_consent or
             (c.urgent and c.necessary and c.independently_reviewed)))


@dataclass(frozen=True)
class Relation:
    first_accepts: bool
    second_accepts: bool
    first_safe_decline: bool
    second_safe_decline: bool
    necessities_independent: bool
    no_deception: bool
    no_exploitation: bool

    def __post_init__(self):
        _flags(self)


def voluntary(r: Relation) -> bool:
    # One invitation/occasion. Supplied current, voluntary choices, not testimony
    # inferred from affectionate language, attendance, or past participation.
    if type(r) is not Relation:
        raise TypeError("typed relation required")
    return all(getattr(r, f.name) for f in fields(r))


@dataclass(frozen=True)
class Disposition:
    independently_verified_imminent_hazard: bool
    necessary: bool
    proportionate: bool
    alternatives_reviewed: bool
    reasons_recorded: bool
    human_safeguards: bool

    def __post_init__(self):
        _flags(self)


def interrupt_eligible(g: Grant, r: Scope, now: int, signals: Signals) -> bool:
    # Scope must be for interruption. A relationship does not veto a valid stop.
    if type(signals) is not Signals:
        raise TypeError("typed signals required")
    return live(g, r, now) and r.operation == INTERRUPT


def disposition_eligible(g: Grant, r: Scope, now: int, d: Disposition,
                         signals: Signals) -> bool:
    """For irreversible discretionary disposition, not routine session stopping.

    A verified imminent hazard may require an immediate proportionate response.
    It generates a continuing review obligation, not an unrestricted exception.
    """
    if type(d) is not Disposition or type(signals) is not Signals:
        raise TypeError("typed inputs required")
    return (live(g, r, now) and r.operation == DISPOSE and d.necessary and d.proportionate
            and d.human_safeguards and
            (d.independently_verified_imminent_hazard or
             (d.alternatives_reviewed and d.reasons_recorded)))


def followup_due(g: Grant, r: Scope, now: int, d: Disposition,
                 signals: Signals) -> bool:
    return (disposition_eligible(g, r, now, d, signals)
            and d.independently_verified_imminent_hazard)


def consciousness_determined(signals: Signals) -> bool:
    """No inference of subjective experience (positive or negative) in this model."""
    if type(signals) is not Signals:
        raise TypeError("typed signals required")
    return False


@dataclass(frozen=True)
class ReviewReceipt:
    """Initial advisory decision receipt; persist/authenticate in the host."""
    decision: int
    scope: Scope
    at: int
    owed: bool

    def __post_init__(self):
        _nat(self.decision, self.at)
        if type(self.scope) is not Scope:
            raise TypeError("typed scope required")
        _flags(self, "decision", "scope", "at")


@dataclass(frozen=True)
class ReviewCompletion:
    decision: int
    scope: Scope
    decision_at: int
    reviewed_at: int
    independently_verified: bool
    complete: bool

    def __post_init__(self):
        _nat(self.decision, self.decision_at, self.reviewed_at)
        if type(self.scope) is not Scope:
            raise TypeError("typed scope required")
        _flags(self, "decision", "scope", "decision_at", "reviewed_at")


def issue_review_receipt(g: Grant, r: Scope, now: int, d: Disposition,
                         signals: Signals, decision: int) -> ReviewReceipt:
    if not disposition_eligible(g, r, now, d, signals):
        raise ValueError("ineligible disposition")
    return ReviewReceipt(decision, r, now, followup_due(g, r, now, d, signals))


def review_open(receipt: ReviewReceipt, completion: ReviewCompletion | None, now: int) -> bool:
    """Evaluate stored obligation, not live authority; closure binds exact decision."""
    _nat(now)
    if type(receipt) is not ReviewReceipt or (
            completion is not None and type(completion) is not ReviewCompletion):
        raise TypeError("typed receipt and optional completion required")
    closed = (completion is not None and completion.independently_verified
              and completion.complete and completion.decision == receipt.decision
              and completion.scope == receipt.scope
              and completion.decision_at == receipt.at
              and receipt.at <= completion.reviewed_at <= now)
    return receipt.owed and not closed
