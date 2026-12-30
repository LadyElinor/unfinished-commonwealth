"""Read-only finite terms-change rehearsal; supplied evidence is not authenticated."""
from dataclasses import dataclass, replace, asdict
from itertools import product
import json

@dataclass(frozen=True)
class Ordinary:
    old_revision: int
    new_revision: int
    notice_revision: int
    consent_revision: int
    notice_time: int
    effective_time: int
    min_notice: int
    notice_verified: bool | None
    informed_opt_in: bool | None
    old_access_verified: bool | None
    portable_verified: bool | None
    protected_challenge: bool | None
    accountable_owner: bool | None
    deadline: int
    migration_ready: int
    non_retaliation: bool | None

def ordinary_ok(x: Ordinary) -> bool:
    return (
        x.old_revision < x.new_revision
        and x.min_notice > 0
        and x.notice_revision == x.new_revision == x.consent_revision
        and x.notice_time + x.min_notice <= x.effective_time
        and x.migration_ready <= x.deadline
        and all(a is True for a in (x.notice_verified, x.informed_opt_in,
            x.old_access_verified, x.portable_verified, x.protected_challenge,
            x.accountable_owner, x.non_retaliation))
    )

@dataclass(frozen=True)
class Emergency:
    episode_start: int
    start: int
    now: int
    expires: int
    max_duration: int
    necessary: bool | None
    scoped: bool | None
    least_intrusive: bool | None
    independent_review: bool | None
    notice_or_recorded_deferral: bool | None
    review_due: int

def emergency_ok(x: Emergency) -> bool:
    return (
        x.episode_start <= x.start <= x.now < x.expires <= x.episode_start + x.max_duration
        and x.now <= x.review_due
        and all(a is True for a in (x.necessary, x.scoped, x.least_intrusive,
            x.independent_review, x.notice_or_recorded_deferral))
    )

@dataclass(frozen=True)
class Outcome:
    required_scope: int
    receipt_scope: int
    required_revision: int
    receipt_revision: int
    observed_effect: bool | None
    independent_receipt: bool | None
    remedy_satisfied: bool | None
    unanswered_objection: bool

def closed(x: Outcome) -> bool:
    return (x.required_scope == x.receipt_scope
            and x.required_revision == x.receipt_revision
            and all(a is True for a in (x.observed_effect, x.independent_receipt,
                x.remedy_satisfied)) and not x.unanswered_objection)

@dataclass(frozen=True)
class Participant:
    name: str
    migration_days: int
    daily_delay_cost: int
    migration_cost: int

MOBILE = Participant("mobile", 2, 50, 100)
DEPENDENT = Participant("dependent", 30, 300, 4000)

def episode(p: Participant, notice: bool, consent: bool, exit_period: bool,
            *, portable: bool = True, export_delay: int = 0,
            retaliatory_cutoff: bool = False, exit_days: int = 30) -> dict:
    """All participants prefer declining. Hypothetical days and USD; no provider observations.
    At effect day 0, the old service ends unless usable transition access persists.
    A gap means lost usable service if the participant refuses. Without consent, continuing
    through the gap instead entails potential non-consensual processing, not proven exposure.
    Export delay consumes available time, and unportable data leaves migration unresolved.
    """
    lead = 10 if notice else 0
    grace = exit_days if exit_period and not retaliatory_cutoff else 0
    # Horizon is 30 days after effect; completion day may lie beyond it.
    ready = export_delay + p.migration_days - lead if portable else None
    gap = max(0, min(30, ready if ready is not None else 30) - grace)
    # Lost service is the interval [grace,max(grace,ready)), censored at day 30.
    missed = sum(grace <= d < grace + gap for d in (1, 7, 14, 28))
    feasible = ready is not None and ready <= grace
    return dict(participant=p.name, notice=notice, consent=consent, exit=exit_period,
                ready_day=ready, grace_days=grace, lost_service_days=gap,
                missed_deadlines=missed, delay_cost_usd=gap*p.daily_delay_cost,
                migration_cost_usd=p.migration_cost if ready is not None else None,
                actual_exit_feasible=feasible, nonconsensual_continuation_risk=not feasible and not consent,
                forced_choice=not feasible, estimated_uncovered_days=(max(0, ready-grace) if ready is not None else None), unresolved_migration=ready is None or ready > 30)

def matrix() -> list[dict]:
    return [episode(p,n,c,e) for n,c,e in product((False, True), repeat=3)
            for p in (MOBILE, DEPENDENT)]

def adversarial() -> dict:
    return {
        "delayed_export": episode(DEPENDENT,True,True,True,export_delay=20),
        "unportable_export": episode(DEPENDENT,True,True,True,portable=False,exit_days=10),
        "retaliatory_cutoff": episode(DEPENDENT,True,True,True,retaliatory_cutoff=True),
        "short_transition": episode(DEPENDENT,True,True,True,exit_days=5),
        "sufficient_transition": episode(DEPENDENT,True,True,True,exit_days=20),
    }

if __name__ == "__main__":
    print(json.dumps({"scope":"synthetic; no model calls or provider evidence",
                      "matrix":matrix(), "adversarial": adversarial()}, indent=2))
