"""Trace reported dependencies of fictional consultation issues. Read only."""

import argparse
import json
from pathlib import Path

from commonwealth.consultation_v1 import _identifier, _ids, review
from commonwealth.discernment_v1.engine import fields, require
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.study_v1.engine import digest


def trace(packet, record):
    """Follow a bounded graph of declared sources without inferring independence."""
    report = review(packet)
    fields(record, "version consultation_digest records revisit")
    require(record["version"] == "source-trace-1", "unknown source trace")
    require(record["consultation_digest"] == report["packet_digest"], "different consultation")
    rows = record["records"]
    require(type(rows) is list and len(rows) <= 128, "bounded records required")
    parents, kinds = {}, {}
    for row in rows:
        fields(row, "id kind parents")
        key, kind = row["id"], row["kind"]
        _identifier(key)
        require(key not in parents, "duplicate record")
        require(kind in ("observation", "simulation", "unknown", "derived"), "unknown kind")
        parents[key] = _ids(row["parents"])
        require(bool(parents[key]) == (kind == "derived"), "only derived records need parents")
        kinds[key] = kind
    revisit = _ids(record["revisit"])
    require(revisit <= parents.keys(), "unknown review target")
    paths = {}

    def upstream(key, active):
        require(key in parents, "undeclared record")
        require(key not in active, "circular source history")
        if key not in paths:
            ancestors = {key}
            for parent in parents[key]:
                ancestors.update(upstream(parent, active | {key}))
            paths[key] = ancestors
        return paths[key]

    for key in parents:
        upstream(key, set())
    issues, uses = {}, {}
    for issue in packet["issues"]:
        cited = issue["sources"]
        chain = set()
        for key in cited:
            chain.update(upstream(key, set()))
        origins = {key for key in chain if not parents[key]}
        for key in origins:
            uses.setdefault(key, []).append(issue["id"])
        issues[issue["id"]] = {
            "origins": {key: kinds[key] for key in sorted(origins)},
            "untraced": not cited or any(kinds[key] == "unknown" for key in origins),
            "has_reported_observation": any(kinds[key] == "observation" for key in origins),
            "revisit": sorted(chain & revisit),
            "consultation_follow_up": report["issues"][issue["id"]]["follow_up"],
        }
    return {"case": report["case"], "revision": report["revision"],
            "consultation_digest": report["packet_digest"], "trace_digest": digest(record),
            "shared_origins": {k: sorted(ids) for k, ids in uses.items() if len(ids) > 1},
            "affected_records": sorted(k for k, chain in paths.items() if chain & revisit),
            "issues": issues, "authority_granted": False, "independence": "unassessed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consultation", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        result = trace(load_packet(args.consultation), load_packet(args.trace))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
