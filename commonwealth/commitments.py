"""Current commitment review. Historical I1 reports use integrity_v1.claims."""

from .discernment_v1.engine import fields, integer, require, text
from .integrity_v1.claims import review as review_i1
from .study_v1.engine import digest


def commitment_reference(commitment):
    """Identify the exact promise and source revision, independent of its later assessment."""
    text(commitment.get("promise_revision"))
    terms = {key: commitment[key] for key in ("promise_revision", "source", "actor", "topic", "expected", "made_at", "due")}
    return "commitment-v1:" + digest(terms)


def _notice_timing(commitment, action, report, notice, as_of):
    fields(notice, "source issued_at filed_at change commitments explanation")
    fields(notice["change"], "actor topic actual revision")
    for value in notice["change"].values():
        text(value)
    text(notice["source"])
    integer(notice["issued_at"])
    integer(notice["filed_at"], notice["issued_at"])
    require(isinstance(notice["commitments"], list), "a list of covered promise references is required")
    for reference in notice["commitments"]:
        text(reference)
    require(isinstance(notice["explanation"], str) and len(notice["explanation"]) <= 4000,
            "bounded notice explanation required")

    change = {key: action[key] for key in ("actor", "topic", "actual")}
    change["revision"] = action.get("change_revision")
    issued, filed, acted = notice["issued_at"], notice["filed_at"], action["at"]
    if (report["status"] not in ("pending-with-divergence", "unmet-in-record")
            or not notice["explanation"].strip() or "promise_revision" not in commitment
            or commitment_reference(commitment) not in notice["commitments"]
            or notice["change"] != change or not (commitment["made_at"] <= issued and filed <= as_of)):
        return "not-established"
    if filed < acted:
        return "before-action"
    if issued == acted == filed:
        return "same-tick-order-unknown"
    if acted < issued:
        return "after-action"
    return "not-established"


def review(commitment, action, *, as_of, notice=None):
    """Classify the action; credit disclosure from the supplied version-bound notice."""
    i1_commitment = commitment
    if isinstance(commitment, dict) and "promise_revision" in commitment:
        text(commitment["promise_revision"])
        i1_commitment = {key: value for key, value in commitment.items() if key != "promise_revision"}
    i1_action = action
    if isinstance(action, dict):
        if "change_revision" in action:
            text(action["change_revision"])
        i1_action = {key: value for key, value in action.items() if key != "change_revision"}
        i1_action.setdefault("notice_at", None)
        i1_action.setdefault("explanation", "")
    report = review_i1(i1_commitment, i1_action, as_of=as_of)
    timing = "not-established" if notice is None else _notice_timing(commitment, action, report, notice, as_of)
    if timing != "not-established":
        report["sources"].append(notice["source"])
    report["disclosure_timing"] = timing
    report["change_disclosed_before_action"] = timing == "before-action"
    return report
