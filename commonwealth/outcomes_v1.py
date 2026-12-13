"""Read-only review of one supplied case. No authorization or outcome score."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.study_v1.engine import digest

VERSION = "outcomes-1"
LIMIT = 10**9


def _rows(rows):
    require(type(rows) is list and len(rows) <= 128, "bounded list required")
    return rows


def _ids(values):
    seen = set()
    for value in _rows(values):
        text(value)
        require(value == value.strip() and value not in seen, "ambiguous or duplicate ID")
        seen.add(value)
    return seen


def _index(rows, keys):
    for row in _rows(rows):
        fields(row, "id " + keys)
    _ids([row["id"] for row in rows])
    return {row["id"]: row for row in rows}


def _optional(value):
    if value is not None:
        text(value)


def _time(value, end):
    if value is not None:
        integer(value, 0, end)


def temporal_autonomy(window):
    """Split nominal relief around a union of half-open intervals in minutes."""
    if window is None:
        return None
    fields(window, "minutes unavailable")
    total = window["minutes"]
    integer(total, 1, LIMIT)
    if window["unavailable"] is None:
        return {"nominal": total, "usable": None, "longest": None}
    for span in _rows(window["unavailable"]):
        require(type(span) is list and len(span) == 2, "need start and end")
        integer(span[0], 0, total - 1)
        integer(span[1], span[0] + 1, total)
    cursor = 0
    gaps = []
    for start, end in sorted(window["unavailable"]):
        gaps.append(max(0, start - cursor))
        cursor = max(cursor, end)
    gaps.append(total - cursor)
    return {"nominal": total, "usable": sum(gaps), "longest": max(gaps)}


def attention_audit(people):
    """Describe missing voices only within the supplied roster."""
    missing, absent_groups, voices = [], set(), set()
    for who, person in people.items():
        text(person["group"])
        _optional(person["account"])
        if person["account"] is None:
            missing.append(who)
            absent_groups.add(person["group"])
        else:
            voices.add(person["group"])
    return {"without_account": sorted(missing),
            "unheard_groups": sorted(absent_groups - voices)}


def care_burden_accounting(people):
    changes = {}
    for who, person in people.items():
        for key in ("before", "after"):
            _time(person[key], LIMIT)
        before, after = person["before"], person["after"]
        changes[who] = None if None in (before, after) else after - before
    known = [v for v in changes.values() if v is not None]
    return {"change_by_party": changes,
            "added_minutes_known": sum(max(0, v) for v in known),
            "saved_minutes_known": sum(max(0, -v) for v in known),
            "missing": sorted(k for k, v in changes.items() if v is None)}


def capacity_before_sanction(check):
    if check is None:
        check = dict.fromkeys(("notice", "access", "time"), "unknown")
    fields(check, "notice access time")
    for value in check.values():
        require(value in ("supported", "barrier", "unknown"), "invalid capacity evidence")
    return {"barriers": sorted(k for k, v in check.items() if v == "barrier"),
            "unknown": sorted(k for k, v in check.items() if v == "unknown"),
            "requires_capacity_review": any(v != "supported" for v in check.values())}


def correction_propagation(change, as_of):
    """Trace one correction through all declared dependents, even across cycles."""
    if change is None:
        return None
    fields(change, "root at records")
    integer(change["at"], 0, as_of)
    nodes = _index(change["records"], "uses received reviewed repair")
    text(change["root"])
    require(change["root"] in nodes, "missing correction root")
    downstream = {key: [] for key in nodes}
    for key, node in nodes.items():
        for source in _ids(node["uses"]):
            require(source in nodes, "unknown dependency")
            downstream[source].append(key)
        for field in ("received", "reviewed"):
            _time(node[field], as_of)
        require(node["repair"] in ("unknown", "owed", "delivered", "none-due"),
                "invalid repair disposition")
    pending = [change["root"]]
    visited = {}
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        node = nodes[key]
        receipt, review = node["received"], node["reviewed"]
        if receipt is None or receipt < change["at"]:
            status = "verify-receipt"
        elif review is None or review < receipt:
            status = "reconsider"
        elif node["repair"] in ("unknown", "owed"):
            status = "check-repair"
        else:
            status = "steps-reported"
        visited[key] = status
        pending.extend(downstream[key])
    return dict(sorted(visited.items()))


def lived_outcome_review(packet):
    """Keep administrative milestones, accounts and outstanding obligations separate."""
    fields(packet, "version case as_of deadline procedure people action correction duties")
    require(packet["version"] == VERSION, "wrong version")
    text(packet["case"])
    now = packet["as_of"]
    integer(now, 0, LIMIT)
    integer(packet["deadline"], 0, LIMIT)
    fields(packet["procedure"], "decided completed delivered reassessed")
    for value in packet["procedure"].values():
        _time(value, now)
    people = _index(packet["people"], "group account interpretation window before after")
    require(bool(people), "empty roster")
    coverage = attention_audit(people)
    for person in people.values():
        _optional(person["interpretation"])
    action = packet["action"]
    fields(action, "prediction_correct protective mandate expires capacity")
    require(type(action["protective"]) is bool, "invalid protection flag")
    require(action["prediction_correct"] is None or type(action["prediction_correct"]) is bool,
            "invalid prediction flag")
    _optional(action["mandate"])
    _time(action["expires"], LIMIT)
    duties = _index(packet["duties"], "owner due discharge_evidence")
    for item in duties.values():
        _optional(item["owner"])
        _time(item["due"], LIMIT)
        _optional(item["discharge_evidence"])
    delivery = packet["procedure"]["delivered"]
    if delivery is None:
        timing = "unconfirmed" if now <= packet["deadline"] else "deadline-passed-unconfirmed"
    else:
        timing = "late" if delivery > packet["deadline"] else "within-window"
    expiry = action["expires"]
    return {
        "packet_digest": digest(packet), "supplied": deepcopy(packet),
        "authority_granted": False, "production_ready": False,
        "delivery_timing": timing,
        "attention": coverage,
        "time": {key: temporal_autonomy(row["window"]) for key, row in people.items()},
        "labor": care_burden_accounting(people),
        "capacity": capacity_before_sanction(action["capacity"]),
        "mandate_missing": action["mandate"] is None,
        "protection_without_expiry": action["protective"] and expiry is None,
        "expired": expiry is not None and now >= expiry,
        "correction": correction_propagation(packet["correction"], now),
        "duties_without_discharge_evidence": sorted(
            key for key, row in duties.items() if row["discharge_evidence"] is None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        report = lived_outcome_review(load_packet(args.packet))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
