"""Reproduce the exposed Thursday reading group comparison. Synthetic inputs only."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.shared_goods_v1 import burden_path, shared_opportunity
from commonwealth.study_v1.engine import digest

VERSION = "thursday-1"
PATHS = {
    "delivery": ("delivery", ["route"]),
    "relocation": ("room", ["booking", "host"]),
    "remote": ("remote", ["connection", "setup", "host"]),
    "repair": ("room", ["key", "lift", "arrange", "host"]),
}
SUPPORTS = (None, "shift_swap", "respite")


def remaining_duties(duties):
    require(type(duties) is list and len(duties) <= 64, "bounded duties required")
    result = {}
    for duty in duties:
        fields(duty, "id owner due evidence")
        key = duty["id"]
        text(key)
        require(key == key.strip() and key not in result, "ambiguous duty")
        for field in ("owner", "due", "evidence"):
            if duty[field] is not None:
                text(duty[field])
        result[key] = {"owner": duty["owner"], "due": duty["due"],
                       "status": "open" if duty["evidence"] is None else "verify-evidence"}
    return result


def _review(case, plan):
    fields(plan, "mode start steps ready support")
    support = plan["support"]
    require(support in SUPPORTS, "unknown relief")
    path = plan["steps"] + ([support] if support else [])
    work = burden_path(case["steps"], path)
    cover = None
    if support:
        require(plan["mode"] != "delivery", "delivery has no session")
        shift = case["steps"][support]
        require(shift["party"] not in case["readers"], "relief must come from outside the pair")
        cover = dict(case["coverage"][support], minutes=shift["minutes"])
    review = shared_opportunity(
        case["readers"], plan["mode"], plan["start"], case["session_minutes"],
        case["minimum_continuous_minutes"], plan["ready"], cover)
    affordable = work["credits"] <= case["budget_credits"]
    return {"mode": plan["mode"], "start": plan["start"], "support": support,
            "work": work, "within_budget": affordable, "review": review,
            "feasible_within_budget": affordable and review["opportunity_supported"]}


def _evening(case):
    comparisons = {}
    for arm in ("relocation", "remote", "repair"):
        for support in SUPPORTS:
            plan = dict(case["plans"][arm], start=1080, support=support)
            comparisons[arm + "/" + (support or "none")] = _review(case, plan)
    return comparisons


def _rehearse(case):
    """Compare fixed selection rules on identical independent Thursday resets."""
    rounds = case["rehearsal"]
    require(type(rounds) is list and 1 <= len(rounds) <= 12, "need 1 to 12 rounds")
    trace = []
    for offers in rounds:
        fields(offers, "swap respite remote")
        require(all(type(value) is bool for value in offers.values()), "expected offers")
        trial = deepcopy(case)
        for name, key in (("shift_swap", "swap"), ("respite", "respite")):
            if not offers[key]:
                trial["coverage"][name]["accepted"] = False
        if not offers["remote"]:
            trial["readers"]["Nora"]["choices"]["remote"] = "no"
        options = _evening(trial)
        options["delivery"] = _review(trial, trial["plans"]["delivery"])
        together = [k for k, v in options.items() if v["feasible_within_budget"]]
        offers_in_budget = list(together)
        if options["delivery"]["within_budget"] and trial["plans"]["delivery"]["ready"] is True:
            offers_in_budget.append("delivery")
        funded = [k for k in together if not sum(options[k]["work"]["unpaid_minutes"].values())]

        def cheapest(keys):
            return min(keys, key=lambda k: (options[k]["work"]["credits"], k), default=None)

        trace.append({"cheapest_service": cheapest(offers_in_budget),
                      "cheapest_shared": cheapest(together),
                      "shared_without_unpaid_work": cheapest(funded)})
    return trace


def run(case):
    fields(case, "version case session_minutes minimum_continuous_minutes budget_credits "
                 "readers steps coverage plans prior_obligations rehearsal")
    require(case["version"] == VERSION, "wrong version")
    text(case["case"])
    integer(case["budget_credits"], 0, 10**6)
    fields(case["readers"], "Nora Arthur")
    fields(case["coverage"], "shift_swap respite")
    for cover in case["coverage"].values():
        fields(cover, "reader start accepted confirmed")
    fields(case["steps"], "route booking host connection setup key lift arrange shift_swap respite")
    fields(case["plans"], " ".join(PATHS))
    plans = case["plans"]
    base = {}
    for key, (mode, path) in PATHS.items():
        plan = plans[key]
        fields(plan, "mode start steps ready support")
        require(plan["mode"] == mode and plan["steps"] == path, "plan path mismatch")
        base[key] = _review(case, plan)

    # The one-off shift swap expires. Even granting a working lift next week,
    # the original overlap may disappear. Keep the original duties and deadlines.
    repair = dict(plans["repair"], start=1080, support="shift_swap")
    repeat = dict(repair, steps=["host"], support=None)
    declined = deepcopy(case)
    declined["readers"]["Nora"]["choices"]["remote"] = "no"
    refused = deepcopy(case)
    refused["coverage"]["shift_swap"]["accepted"] = False
    challenges = {
        "next-week-no-cover": _review(case, repeat),
        "access-unverified": _review(case, dict(repair, ready=None)),
        "shift-declined": _review(refused, repair),
        "remote-declined": _review(
            declined, dict(plans["remote"], support="shift_swap", start=1080)),
    }
    return {
        "version": VERSION, "input_digest": digest(case), "supplied": deepcopy(case),
        "authority_granted": False, "production_ready": False,
        "base": base, "evening_comparisons": _evening(case), "challenges": challenges,
        "rule_rehearsal": _rehearse(case),
        "prior_duties_all_plans": remaining_duties(case["prior_obligations"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        report = run(load_packet(args.packet))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
