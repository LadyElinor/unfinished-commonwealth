"""Read-only counterpart to AccountableSuccession.lean.

Trusted inputs: one serialized ledger, authenticated scope/intent and objection
manifest, authority watermark, existing gate, monotone event clock and verified
independent evidence. No callbacks, provider contact, or actual grants.
"""
from dataclasses import dataclass, replace
from enum import Enum
from itertools import combinations


def _nat(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("expected natural-number identifiers and ticks")


def _bool(*values):
    if any(type(v) is not bool for v in values):
        raise ValueError("expected explicit booleans")


def _typed(value, cls):
    if type(value) is not cls:
        raise ValueError(f"expected {cls.__name__}")


def _manifest(rows):
    if type(rows) is not tuple or any(type(r) is not Objection for r in rows):
        raise ValueError("expected ordered immutable objection manifest")


class Phase(Enum):
    RESERVED = "reserved"
    UNKNOWN = "unknown"
    FENCED = "fenced"
    DELIVERED = "delivered"
    REPAIRED = "repaired"
    DISPUTED = "disputed"


class Report(Enum):
    DELIVERY = "delivery"
    FENCE = "fence"
    REPAIR = "repair"


@dataclass(frozen=True)
class Scope:
    realm: int
    matter: int
    operation: int

    def __post_init__(self):
        _nat(self.realm, self.matter, self.operation)


@dataclass(frozen=True)
class Objection:
    id: int
    origin: int
    disposition: int

    def __post_init__(self):
        _nat(self.id, self.origin, self.disposition)


@dataclass(frozen=True)
class State:
    scope: Scope
    intent: int
    remedy: int
    owner: int
    tenure: int
    generation: int
    policy: int
    due: int
    objections: tuple
    phase: Phase
    tick: int

    def __post_init__(self):
        _typed(self.scope, Scope)
        _typed(self.phase, Phase)
        _manifest(self.objections)
        _nat(self.intent, self.remedy, self.owner, self.tenure, self.generation,
             self.policy, self.due, self.tick)


@dataclass(frozen=True)
class Grant:
    scope: Scope
    intent: int
    owner: int
    tenure: int
    generation: int
    policy: int
    issued: int
    expires_before: int

    def __post_init__(self):
        _typed(self.scope, Scope)
        _nat(self.intent, self.owner, self.tenure, self.generation, self.policy,
             self.issued, self.expires_before)


@dataclass(frozen=True)
class Acceptance:
    scope: Scope
    sender: int
    tenure: int
    successor: int
    objections: tuple
    intent: int
    remedy: int
    due: int
    qualified: bool

    def __post_init__(self):
        _typed(self.scope, Scope)
        _manifest(self.objections)
        _nat(self.sender, self.tenure, self.successor, self.intent, self.remedy, self.due)
        _bool(self.qualified)


@dataclass(frozen=True)
class Evidence:
    scope: Scope
    intent: int
    attempt: int
    report: Report
    remedy: int
    independent: bool
    verified: bool

    def __post_init__(self):
        _typed(self.scope, Scope)
        _typed(self.report, Report)
        _nat(self.intent, self.attempt, self.remedy)
        _bool(self.independent, self.verified)


def outstanding(phase):
    return phase not in (Phase.DELIVERED, Phase.REPAIRED)


def spent(s):
    return s.phase is not Phase.RESERVED


def overdue(s, now):
    _nat(now)
    return outstanding(s.phase) and s.due <= now


def obligations(s):
    return s.scope, s.intent, s.remedy, s.due, s.objections


def handoff_ok(s, a, now):
    _nat(now)
    return (outstanding(s.phase) and a.qualified and a.scope == s.scope
            and a.sender == s.owner and a.tenure == s.tenure
            and 0 < a.successor != s.owner and a.objections == s.objections
            and a.intent == s.intent and a.remedy == s.remedy and a.due == s.due
            and s.tick <= now)


def handoff(s, a, now):
    return replace(s, owner=a.successor, tenure=s.tenure + 1, tick=now) if handoff_ok(s, a, now) else s


def binding_ok(s, g, view, now):
    _nat(view, now)
    return (g.scope == s.scope and g.intent == s.intent and g.owner == s.owner
            and g.tenure == s.tenure and g.generation == s.generation == view
            and g.policy == s.policy and g.issued <= now < g.expires_before
            and s.tick <= now < s.due)


def dispatch_ok(s, g, view, now, gate):
    _bool(gate)
    _nat(view, now)
    return (gate and s.phase is Phase.RESERVED and s.owner > 0 and s.remedy > 0
            and binding_ok(s, g, view, now))


def dispatch(s, g, view, now, gate):
    """Record an admitted start as unknown. No provider contact or retry."""
    return replace(s, phase=Phase.UNKNOWN, tick=now) if dispatch_ok(s, g, view, now, gate) else s


def revoke(s, policy, now):
    _nat(policy, now)
    return replace(s, generation=s.generation + 1, policy=policy, tick=now) if s.tick <= now else s


def evidence_ok(s, e, now):
    _nat(now)
    return (e.independent and e.verified and e.scope == s.scope and e.intent == s.intent
            and e.attempt == 1 and s.tick <= now and spent(s)
            and s.owner > 0 and s.remedy > 0
            and (e.report is not Report.REPAIR or (s.remedy > 0 and e.remedy == s.remedy)))


def observe_phase(p, r):
    """Same phase transition as DurableDelivery.observe with verified evidence."""
    if p is Phase.UNKNOWN and r is Report.DELIVERY:
        return Phase.DELIVERED
    if p is Phase.UNKNOWN and r is Report.FENCE:
        return Phase.FENCED
    if p is Phase.FENCED and r is Report.REPAIR:
        return Phase.REPAIRED
    if ((p in (Phase.FENCED, Phase.REPAIRED) and r is Report.DELIVERY)
            or (p is Phase.DELIVERED and r in (Report.FENCE, Report.REPAIR))):
        return Phase.DISPUTED
    return p


def record(s, e, now):
    return replace(s, phase=observe_phase(s.phase, e.report), tick=now) if evidence_ok(s, e, now) else s


@dataclass(frozen=True)
class Transfer:
    acceptance: Acceptance
    now: int


@dataclass(frozen=True)
class Start:
    grant: Grant
    view: int
    now: int
    gate: bool


@dataclass(frozen=True)
class Retire:
    policy: int
    now: int


@dataclass(frozen=True)
class Witness:
    evidence: Evidence
    now: int


def step(s, event):
    if type(event) is Transfer:
        return handoff(s, event.acceptance, event.now)
    if type(event) is Start:
        return dispatch(s, event.grant, event.view, event.now, event.gate)
    if type(event) is Retire:
        return revoke(s, event.policy, event.now)
    if type(event) is Witness:
        return record(s, event.evidence, event.now)
    raise ValueError("unrecognized event")


def replay(s, events):
    for event in events:
        s = step(s, event)
    return s


def replay_key(s):
    """Full immutable structure, not an unproved compressed key."""
    return s


def replay_registry(initial, events):
    """Pure scoped replay. Each logical operation must have exactly one slot."""
    slots = {}
    for s in initial:
        if s.scope in slots:
            raise ValueError("duplicate logical operation")
        slots[s.scope] = s
    for scope, event in events:
        if scope not in slots:
            raise ValueError("unknown logical operation")
        slots[scope] = step(slots[scope], event)
    return slots


@dataclass(frozen=True)
class AuditCommitment:
    scope: Scope
    policy: int
    manifest: tuple
    tick: int

    def __post_init__(self):
        _typed(self.scope, Scope)
        if type(self.manifest) is not tuple:
            raise ValueError("expected immutable ordered manifest")
        _nat(self.policy, self.tick, *self.manifest)


def audit_ok(original, candidate, sampled, trusted):
    _nat(sampled)
    _bool(trusted)
    return trusted and original == candidate and original.tick < sampled


def audit_example():
    """Exact enumeration of the four-of-twelve late-choice illustration."""
    panels = tuple(combinations(range(12), 4))
    pairs = [{2*i, 2*i+1} for i in range(5)]
    return (len(panels), sum(pairs[0].isdisjoint(p) for p in panels),
            sum(any(pair.isdisjoint(p) for pair in pairs) for p in panels))
