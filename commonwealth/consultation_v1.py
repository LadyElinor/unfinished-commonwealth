"""Review a synthetic consultation record. No votes, orders or consent inference."""

import argparse
import json
from pathlib import Path

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.study_v1.engine import digest

VERSION = "consultation-1"


def _identifier(value):
    text(value)
    require(value == value.strip(), "ambiguous identifier")


def _ids(values):
    require(type(values) is list and len(values) <= 128, "bounded list required")
    for value in values:
        _identifier(value)
    require(len(values) == len(set(values)), "duplicate identifier")
    return set(values)


def _reply(reply, issue, packet, cutoff):
    missing = "unconfirmed" if packet["as_of"] < cutoff else "window-closed-unconfirmed"
    if reply is None:
        return {"timing": missing,
                "revision": "unconfirmed", "disposition": None}
    fields(reply, "revision office disposition reason change issued received")
    _identifier(reply["revision"])
    text(reply["office"])
    text(reply["reason"])
    choice = reply["disposition"]
    require(choice in ("adopt", "modify", "decline", "defer"), "invalid disposition")
    if choice in ("adopt", "modify"):
        text(reply["change"])
    else:
        require(reply["change"] is None, "no change may be attributed to this disposition")
    integer(reply["issued"], issue["filed"], packet["as_of"])
    current = reply["revision"] == packet["revision"]
    if current:
        require(reply["issued"] >= packet["published"], "reply predates revision")
    received = reply["received"]
    if received is None:
        timing = missing
    else:
        integer(received, reply["issued"], packet["as_of"])
        timing = "before-close" if received < cutoff else "late"
    return {"timing": timing, "revision": "current" if current else "different",
            "disposition": choice}


def review(packet):
    """Flag gaps relative to a supplied roster, revision and exclusive cutoff."""
    fields(packet, "version case revision published as_of closes groups issues")
    require(packet["version"] == VERSION, "unknown consultation version")
    for name in ("case", "revision"):
        _identifier(packet[name])
    now, close = packet["as_of"], packet["closes"]
    integer(now, 0, 10**9)
    integer(close, 0, 10**9)
    integer(packet["published"], 0, now)
    groups = _ids(packet["groups"])
    require(groups, "name the intended groups")
    rows = packet["issues"]
    require(type(rows) is list and len(rows) <= 128, "bounded issues required")
    seen, sources, findings = set(), {}, {}
    for row in rows:
        fields(row, "id group filed closes account summary dispute sources reply")
        key = row["id"]
        _identifier(key)
        require(key not in findings, "duplicate issue")
        _identifier(row["group"])
        require(row["group"] in groups, "group missing from roster")
        seen.add(row["group"])
        for name in ("account", "summary"):
            text(row[name])
        integer(row["filed"], 0, now)
        integer(row["closes"], 0, 10**9)
        cutoff = min(close, row["closes"])
        for source in _ids(row["sources"]):
            sources.setdefault(source, []).append(key)
        result = _reply(row["reply"], row, packet, cutoff)
        follow_up = []
        if row["dispute"] is not None:
            text(row["dispute"])
            follow_up.append("review-disputed-summary")
        if row["reply"] is None:
            follow_up.append("seek-answer")
        else:
            if result["revision"] == "different":
                follow_up.append("check-new-terms")
            if result["disposition"] == "defer":
                follow_up.append("return-to-deferred-issue")
            if row["reply"]["received"] is None:
                follow_up.append("verify-receipt")
        if result["timing"] in ("late", "window-closed-unconfirmed"):
            follow_up.append("review-lost-opportunity")
        findings[key] = dict(result, closes=cutoff, follow_up=follow_up)
    return {
        "version": VERSION, "case": packet["case"], "packet_digest": digest(packet),
        "revision": packet["revision"], "as_of": now,
        "published_before_close": packet["published"] < close,
        "groups_without_accounts": sorted(groups - seen),
        "shared_sources": {s: sorted(ids) for s, ids in sources.items() if len(ids) > 1},
        "issues": findings, "authority_granted": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        result = review(load_packet(args.packet))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
