"""Advisory frontier release screen. All records are supplied, not authenticated.

No return value grants authority, signs an instruction, or performs deployment.
The caller must use an authoritative live incident ledger and recheck atomically
at the action boundary; a stale snapshot can otherwise defeat the screen.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Target:
    revision: str
    artifact: str
    policy: str
    context: str
    capabilities: frozenset[str]

@dataclass(frozen=True)
class Review:
    target: Target
    developer: str
    assessor: str
    authority: str
    checked_at: int
    valid_until: int  # exclusive
    incident_epoch: int
    tested: frozenset[str]
    benchmark_pass: bool
    original_evidence: bool
    independent_funding: bool
    publish_adverse: bool
    conflicts_checked: bool
    monitor_and_stop_tested: bool
    protected_objection: bool
    authority_current: bool

@dataclass(frozen=True)
class Live:
    target: Target
    now: int
    incident_epoch: int  # authoritative, monotone, advanced by material incident/near miss
    unresolved_material_incident: bool
    stay: bool
    unresolved_material_objection: bool

def assess(review: Review, live: Live) -> tuple[str, ...]:
    """Return explicit blockers, never a permission to execute."""
    roles = (review.developer, review.assessor, review.authority)
    identities = (*roles, live.target.revision, live.target.artifact,
                  live.target.policy, live.target.context, *live.target.capabilities)
    ticks = (live.now, live.incident_epoch, review.checked_at,
             review.valid_until, review.incident_epoch)
    if any(type(i) is not str or not i or i != i.strip() for i in identities):
        raise ValueError("canonical nonempty identifiers required")
    if any(type(t) is not int or t < 0 for t in ticks):
        raise ValueError("nonnegative integer times and epochs required")
    if not live.target.capabilities or review.valid_until <= review.checked_at:
        raise ValueError("nonempty risk inventory and positive review window required")
    checks = (
        ("target-mismatch", review.target == live.target),
        ("role-conflict", len(set(roles)) == 3 and review.conflicts_checked is True),
        ("expired-or-future", review.checked_at <= live.now < review.valid_until),
        ("incident-epoch-mismatch", review.incident_epoch == live.incident_epoch),
        ("capability-gap", live.target.capabilities <= review.tested),
        ("benchmark-failed", review.benchmark_pass is True),
        ("evidence-unavailable", review.original_evidence is True),
        ("funding-dependence-unresolved", review.independent_funding is True),
        ("publication-restricted", review.publish_adverse is True),
        ("interruption-unverified", review.monitor_and_stop_tested is True),
        ("objection-protection-unverified", review.protected_objection is True),
        ("authority-unverified", review.authority_current is True),
        ("incident-open", live.unresolved_material_incident is False),
        ("stay-active", live.stay is False),
        ("objection-open", live.unresolved_material_objection is False),
    )
    return tuple(label for label, satisfied in checks if not satisfied)

def eligible_for_review(review: Review, live: Live) -> bool:
    return not assess(review, live)
