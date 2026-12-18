"""Read-only comparison of two Thursday routes and a separate follow-up."""
from commonwealth.discernment_v1.engine import fields, require, text
from commonwealth.thursday_v1 import run


def _work(plan):
    work = plan["work"]
    return {(kind, who): minutes for kind in ("paid_minutes", "unpaid_minutes")
            for who, minutes in work[kind].items()}


def review(case, current, other, warrants, reports):
    """Compare evening options for this pair, assuming a common purpose.

    A report is a claim about the current route, never a verified outcome.
    """
    replay = run(case)
    options = replay["evening_comparisons"]
    for key in (current, other):
        text(key)
        require(key in options, "unknown evening route")
    require(current != other, "need distinct routes")
    require(type(warrants) is dict and set(warrants) == {current, other}, "route scope")
    eligible = {}
    for key in (current, other):
        row = warrants[key]
        fields(row, "mandated protects")
        require(all(v is None or type(v) is bool for v in row.values()), "bad assessment")
        eligible[key] = options[key]["feasible_within_budget"] and all(
            v is True for v in row.values())

    before, after = _work(options[current]), _work(options[other])
    changes = [{"kind": k, "party": p, "minutes": after.get((k, p), 0) - before.get((k, p), 0)}
               for k, p in sorted(before.keys() | after.keys())]
    credits = options[other]["work"]["credits"] - options[current]["work"]["credits"]
    deltas = [item["minutes"] for item in changes] + [credits]
    lighter = eligible[other] and max(deltas) <= 0 and min(deltas) < 0

    require(type(reports) is list and len(reports) <= 64, "bounded reports required")
    claims = {p: set() for p in case["readers"]}
    for report in reports:
        fields(report, "digest route reader participated")
        require(report["digest"] == replay["input_digest"] and report["route"] == current,
                "wrong occasion or route")
        text(report["reader"])
        require(report["reader"] in claims and type(report["participated"]) is bool,
                "invalid participation report")
        claims[report["reader"]].add(report["participated"])
    status = {p: ("conflict" if len(values) == 2 else "reported-present" if True in values
                  else "reported-absent" if values else "unknown") for p, values in claims.items()}
    return {"input_digest": replay["input_digest"], "current": current, "alternative": other,
            "eligible_on_assumptions": eligible, "labor_changes": changes,
            "credit_change": credits, "lighter_alternative": lighter,
            "reconsider": not eligible[current] or lighter, "reports": status,
            "duties": replay["prior_duties_all_plans"], "authority_granted": False}
