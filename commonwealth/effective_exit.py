"""Advisory necessary conditions; evidence, independence and authority are external."""
from dataclasses import dataclass

def nat(x):
    return type(x) is int and x >= 0

def verified(x):
    return x is True

def unique_ids(xs):
    return bool(xs) and all(nat(x) for x in xs) and len(set(xs)) == len(xs)

@dataclass(frozen=True)
class Flow:
    tick: int
    available: int
    essential: int
    transition: int
    obligations: int

def prefix_covered(opening, rows):
    """Available means usable by the start of the modeled period, not promised."""
    if not nat(opening):
        return False
    balance = opening
    for r in rows:
        if not all(nat(x) for x in (r.tick, r.available, r.essential,
                                    r.transition, r.obligations)):
            return False
        need = r.essential + r.transition + r.obligations
        if balance + r.available < need:
            return False
        balance += r.available - need
    return True

@dataclass(frozen=True)
class Scenario:
    id: int
    opening: int
    rows: tuple[Flow, ...]
    rights: tuple[bool | None, ...]
    reachable: bool | None
    nonretaliation: bool | None
    independently_checked: bool | None

def robust_exit(required, ticks, rights_count, scenarios):
    """Fixed independent roster (base and adverse) and horizon, no cherry-picking."""
    return (
        unique_ids(required) and len(required) >= 2
        and unique_ids(ticks) and tuple(sorted(ticks)) == tuple(ticks)
        and nat(rights_count) and rights_count > 0
        and tuple(s.id for s in scenarios) == tuple(required)
        and all(nat(s.id) and tuple(r.tick for r in s.rows) == tuple(ticks)
                and len(s.rights) == rights_count and all(map(verified, s.rights))
                and verified(s.reachable) and verified(s.nonretaliation)
                and verified(s.independently_checked)
                and prefix_covered(s.opening, s.rows) for s in scenarios)
    )

@dataclass(frozen=True)
class Dissent:
    challenged: int
    reviewer: int
    received: int
    last_useful: int
    independently_checked: bool | None
    protected: bool | None
    evidence_retained: bool | None

def dissent_route(d):
    return (all(nat(x) for x in (d.challenged, d.reviewer, d.received, d.last_useful))
            and d.challenged != d.reviewer and d.received <= d.last_useful
            and all(map(verified, (d.independently_checked, d.protected, d.evidence_retained))))

@dataclass(frozen=True)
class Request:
    actor: int
    resource: int
    purpose: int
    epoch: int
    now: int
    kind: str
    public_purpose: bool | None
    lawful_terms: bool | None
    conflicts_addressed: bool | None

@dataclass(frozen=True)
class Grant:
    actor: int
    resource: int
    purpose: int
    epoch: int
    expires: int
    verified: bool | None
    live: bool | None

def use_screen(r, g=None):
    """Ordinary skill is not entrusted privilege. Passing is not permission."""
    if not (all(nat(x) for x in (r.actor, r.resource, r.purpose, r.epoch, r.now))
            and verified(r.lawful_terms) and verified(r.conflicts_addressed)):
        return False
    if r.kind == "ordinary":
        return True
    return (r.kind == "entrusted" and verified(r.public_purpose)
            and g is not None and verified(g.verified) and verified(g.live)
            and all(nat(x) for x in (g.actor, g.resource, g.purpose, g.epoch, g.expires))
            and (r.actor, r.resource, r.purpose, r.epoch) ==
                (g.actor, g.resource, g.purpose, g.epoch)
            and r.now <= g.expires)

def ethical_screen(exit_ok, dissent_ok, use_ok, benefit):
    """No magnitude of benefit substitutes for a failed necessary condition."""
    return all(map(verified, (exit_ok, dissent_ok, use_ok))) and nat(benefit)
