"""Current commitment review. Historical I1 reports use integrity_v1.claims."""

from .integrity_v1.claims import review as review_i1


def review(commitment, action, *, as_of):
    """Classify the commitment and timing of a reported, attributable change.

    Times are discrete. At equal timestamps the order is unknown. A dated
    record of disclosure alone cannot establish delivery to a particular person.
    """
    report = review_i1(commitment, action, as_of=as_of)
    notice = action["notice_at"]
    acted = action["at"]
    timing = "not-established"
    if (action["actor"] == commitment["actor"] and action["topic"] == commitment["topic"]
            and action["actual"] != commitment["expected"] and action["explanation"].strip()
            and notice is not None and commitment["made_at"] <= notice <= as_of
            and commitment["made_at"] <= acted <= as_of):
        if notice < acted:
            timing = "before-action"
        elif notice == acted:
            timing = "same-tick-order-unknown"
        else:
            timing = "after-action"
    report["disclosure_timing"] = timing
    report["change_disclosed_before_action"] = timing == "before-action"
    return report
