"""Advisory screen for discretionary escalation; no execution authority.

All evidence and identity labels are curator-supplied observations. The screen
does not authenticate people, establish statutory elements, or adjudicate harm.
"""
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class Escalation:
    case_id: str
    revision: str
    proposer: str
    notice_tick: Optional[int]
    objection_close_tick: Optional[int]
    last_effective_tick: int  # exclusive boundary: after this, relief is too late
    objection_ids: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Assessment:
    case_id: str
    revision: str
    reviewer: str
    reviewed_tick: int
    independent: bool = False
    exact_authority: bool = False
    marginal_necessity: bool = False
    alternatives_examined: bool = False
    harm_origin_established: bool = False
    contest_burden_examined: bool = False
    offense_specific_basis: bool = False
    intake_complete: bool = False
    addressed_objection_ids: Tuple[str, ...] = ()
    adverse_unresolved: bool = True


@dataclass(frozen=True)
class Screen:
    status: str
    blockers: Tuple[str, ...]
    continuing_duties: Tuple[str, ...] = (
        "preserve_access_and_essential_duties",
        "preserve_independent_report_and_challenge",
        "preserve_record_and_correction",
    )
    grants_authority: bool = False


def assess(case: Escalation, receipt: Optional[Assessment], now: int) -> Screen:
    """Evaluate necessity of a stay, never authority to impose escalation.

    Readiness is relative to supplied observations and the stated revision.
    Late review cannot retroactively create a timely opportunity to answer.
    """
    blockers = []
    if not all((case.case_id, case.revision, case.proposer)):
        blockers.append("missing_case_identity")
    if case.notice_tick is None or case.objection_close_tick is None:
        blockers.append("opportunity_unverified")
    elif not (0 <= case.notice_tick < case.objection_close_tick <
              case.last_effective_tick):
        blockers.append("no_effective_opportunity")
    elif case.objection_close_tick > now:
        blockers.append("objection_window_open")
    if now < 0 or case.last_effective_tick <= 0:
        blockers.append("invalid_clock")
    if receipt is None:
        blockers.append("missing_review")
    else:
        if (receipt.case_id, receipt.revision) != (case.case_id, case.revision):
            blockers.append("wrong_scope")
        if not receipt.reviewer or receipt.reviewer == case.proposer or not receipt.independent:
            blockers.append("independence_unverified")
        if (case.objection_close_tick is None or
                receipt.reviewed_tick < case.objection_close_tick or
                receipt.reviewed_tick > now or
                receipt.reviewed_tick >= case.last_effective_tick):
            blockers.append("review_not_effective")
        checks = (
            (receipt.exact_authority, "authority_unverified"),
            (receipt.marginal_necessity, "escalation_necessity_unverified"),
            (receipt.alternatives_examined, "alternatives_unexamined"),
            (receipt.harm_origin_established, "harm_origin_unresolved"),
            (receipt.contest_burden_examined, "contest_burden_unexamined"),
            (receipt.offense_specific_basis, "offense_specific_basis_unverified"),
            (receipt.intake_complete, "intake_incomplete"),
            (not receipt.adverse_unresolved, "material_adverse_evidence_open"),
        )
        blockers.extend(reason for ok, reason in checks if not ok)
        if not set(case.objection_ids).issubset(receipt.addressed_objection_ids):
            blockers.append("objection_unanswered")
    if now >= case.last_effective_tick:
        blockers.append("opportunity_expired")
        return Screen("expired_correction_open", tuple(blockers),
                      Screen.__dataclass_fields__["continuing_duties"].default +
                      ("independent_repair_and_remedy",))
    return Screen("hold" if blockers else "ready_for_independent_decision",
                  tuple(blockers))
