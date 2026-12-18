"""Advisory review of a changed citation, continuing work and a meeting vote."""

import argparse
import json
from pathlib import Path

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.study_v1.engine import digest


def range_review(record):
    """Keep the printed target. Examine every direct numeric child of each candidate."""
    fields(record, "printed first last candidates")
    text(record["printed"])
    first, last = record["first"], record["last"]
    integer(first, 1, 10000)
    integer(last, first, min(first + 255, 10000))
    candidates = record["candidates"]
    require(type(candidates) is list and len(candidates) <= 32, "bounded candidates required")
    findings = []
    for item in candidates:
        fields(item, "locator version children")
        for key in ("locator", "version"):
            text(item[key])
        children = item["children"]
        require(type(children) is list and len(children) <= 512, "bounded children required")
        for n in children:
            integer(n, 1, 10000)
        wanted = range(first, last + 1)
        findings.append({"locator": item["locator"], "version": item["version"],
                         "missing": [n for n in wanted if n not in children],
                         "repeated": [n for n in wanted if children.count(n) > 1]})
    return {"printed": record["printed"], "first": first, "last": last,
            "comparisons": findings, "adopted_replacement": None}


def handoff(record, slot):
    """Assess one exact request. A mandate match cannot settle an outstanding duty."""
    integer(slot, 0, 10**9)
    fields(record, "original proposed owner review_by due useful_until survival basis request mandates")
    for key in ("original", "proposed", "owner", "basis"):
        text(record[key])
    for key in ("review_by", "due", "useful_until"):
        integer(record[key], 0, 10**9)
    require(record["survival"] in ("preserved", "unresolved", "discharged"), "unknown survival")
    request = record["request"]
    fields(request, "actor act matter revision")
    for value in request.values():
        text(value)
    mandates = record["mandates"]
    require(type(mandates) is list and len(mandates) <= 64, "bounded mandates required")
    active = 0
    for grant in mandates:
        fields(grant, "scope valid_from valid_until revoked_at")
        fields(grant["scope"], "actor act matter revision")
        for value in grant["scope"].values():
            text(value)
        integer(grant["valid_from"], 0, 10**9)
        integer(grant["valid_until"], grant["valid_from"], 10**9)
        stop = grant["revoked_at"]
        if stop is not None:
            integer(stop, 0, 10**9)
        if (grant["scope"] == request and grant["valid_from"] <= slot <= grant["valid_until"]
                and (stop is None or slot < stop)):
            active += 1
    cutoff = min(record["due"], record["useful_until"])
    follow = record["survival"] != "discharged"
    return {key: record[key] for key in ("original", "proposed", "owner", "review_by", "due",
                                        "useful_until", "survival", "basis")} | {
        "request": dict(request), "active_matches": active, "follow_up": follow,
        "review_due_now": follow and slot >= min(record["review_by"], cutoff),
        "review_scheduled_too_late": follow and record["review_by"] > cutoff,
        "past_useful_time": slot > record["useful_until"], "past_due": slot > record["due"],
        "timely_scope_match": record["survival"] == "preserved" and slot <= cutoff and active == 1}


def meeting(record):
    """Only the two specified voting routes. No inference about a later act."""
    fields(record, "motion route present yes quorum noticed_open permitted_purpose")
    text(record["motion"])
    p, y = record["present"], record["yes"]
    integer(p, 1, 10000)
    integer(y, 0, p)
    route = record["route"]
    require(route in ("ordinary", "required_closure", "other"), "unknown route")
    facts = [record[k] for k in ("quorum", "noticed_open", "permitted_purpose")]
    require(all(type(x) is bool or x is None for x in facts), "boolean or null required")
    threshold = {"ordinary": (2*p + 2)//3, "required_closure": p//2 + 1}.get(route)
    result = "review"
    if threshold is not None and record["motion"] == "close_meeting":
        if False in facts or y < threshold:
            result = "failed"
        elif all(facts):
            result = "passed"
    return {**record, "closure_vote_threshold": threshold if record["motion"] == "close_meeting" else None,
            "closure_screen": result}


def review(packet):
    fields(packet, "schema slot citation work meeting")
    require(packet["schema"] == "statutory-change-1", "unsupported schema")
    return {"schema": "statutory-review-1", "packet_digest": digest(packet), "slot": packet["slot"],
            "citation": range_review(packet["citation"]), "work": handoff(packet["work"], packet["slot"]),
            "meeting": meeting(packet["meeting"]), "authority_granted": False,
            "permits_execution": False, "external_authority": "NONE"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    print(json.dumps(review(load_packet(parser.parse_args().packet)), indent=2, sort_keys=True))
