"""Read-only rule lineage, joint allocation and delegated time rehearsal."""
import argparse
from itertools import product
import json
from pathlib import Path

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.remediation_v1.__main__ import load_packet
from commonwealth.study_v1.engine import digest


def _name(value):
    text(value)
    require(value == value.strip(), "ambiguous identifier")


def _index(rows, keys, bound):
    require(type(rows) is list and 0 < len(rows) <= bound, "bounded list required")
    result = {}
    for row in rows:
        fields(row, keys)
        _name(row["id"])
        require(row["id"] not in result, "duplicate identifier")
        result[row["id"]] = row
    return result


def trace(nodes, decisions, withdrawn, scope, effective, now):
    """One versioned source per copy. A decision may rely on several rules."""
    rules = _index(nodes, "id source issuer scope", 128)
    cases = _index(decisions, "id bases owner at until", 256)
    _name(scope)
    _name(withdrawn)
    integer(now, 0, 10**9)
    integer(effective, 0, 10**9)
    require(withdrawn in rules and rules[withdrawn]["source"] is None and
            rules[withdrawn]["scope"] == scope, "need exact root and scope")
    status, lineage = {}, {}
    for key, row in rules.items():
        _name(row["issuer"])
        _name(row["scope"])
        chain = []
        cursor = key
        while cursor is not None:
            _name(cursor)
            require(cursor in rules and cursor not in chain, "unresolved or circular source")
            chain.append(cursor)
            cursor = rules[cursor]["source"]
        lineage[key] = chain
        status[key] = ("out-of-scope" if any(rules[n]["scope"] != scope for n in chain)
                       else "withdrawn" if chain[-1] == withdrawn and now >= effective
                       else "retained")
    reopen = {}
    for key, row in cases.items():
        _name(row["owner"])
        integer(row["at"], 0, now)
        integer(row["until"], row["at"], 10**9)
        bases = row["bases"]
        require(type(bases) is list and 0 < len(bases) <= len(rules), "missing bases")
        for basis in bases:
            _name(basis)
            require(basis in rules, "missing rule")
        require(len(set(bases)) == len(bases), "duplicate basis")
        revisit = [n for n in bases if status[n] != "retained"]
        if revisit:
            reopen[key] = dict(owner=row["owner"], until=row["until"], affected=revisit,
                               remaining=[n for n in bases if n not in revisit],
                               action="reopen" if now < row["until"] else "review-loss")
    return {"as_of": now, "effective": effective, "root": withdrawn,
            "lineage": lineage, "status": status, "follow_up": reopen,
            "stale_under_source_only": [n for n in status
                                        if n != withdrawn and status[n] == "withdrawn"]}


def schedule(work, available, reviewer, protect):
    """One unit of capacity per slot. Find a maximum matching by augmenting paths."""
    tasks = _index(work, "id kind slots owner by", 64)
    _name(reviewer)
    require(type(protect) is bool, "unknown priority rule")
    require(isinstance(available, list) and len(available) <= 64, "bounded supply")
    for t in available:
        integer(t, 0, 1440)
    require(len(set(available)) == len(available), "duplicate capacity")
    for task in tasks.values():
        _name(task["owner"])
        integer(task["by"], 1, 1441)
        require(task["kind"] in ("ordinary", "repair", "urgent"), "unknown duty")
        options = task["slots"]
        require(type(options) is list and len(options) <= 64, "bounded options")
        for t in options:
            integer(t, 0, task["by"] - 1)
        require(len(set(options)) == len(options), "duplicate option")
    occupied = {}

    def place(name, seen):
        for t in sorted(tasks[name]["slots"]):
            if t not in available or t in seen:
                continue
            seen.add(t)
            if t not in occupied or place(occupied[t], seen):
                occupied[t] = name
                return True
        return False

    order = sorted(tasks, key=lambda k: protect and tasks[k]["kind"] == "ordinary")
    for key in order:
        place(key, set())
    assigned = {k: t for t, k in sorted(occupied.items())}
    pending = {k: {"owner": task["owner"], "by": task["by"], "kind": task["kind"]}
               for k, task in tasks.items() if k not in assigned}
    return dict(assignment=assigned, open=pending, all_fit=not pending,
                reviewer=reviewer if pending else None, execution=False)


def time_review(offer):
    fields(offer, "person minutes decision refusal_cost")
    _name(offer["person"])
    integer(offer["minutes"], 1, 1440)
    require(offer["decision"] in ("yes", "no", None), "unknown response")
    if offer["refusal_cost"] is not None:
        integer(offer["refusal_cost"], 0, 10**6)
    return {**offer, "screen_passes": offer["decision"] == "yes" and offer["refusal_cost"] == 0,
            "commitment_created": False}


def run(packet):
    fields(packet, "version effective withdraw scope nodes decisions work priority_reviewer volunteer")
    require(packet["version"] == "governance-1", "wrong version")
    tick = packet["effective"]
    integer(tick, 1, 10**9 - 1)
    revisions = [trace(packet["nodes"], packet["decisions"], packet["withdraw"],
                       packet["scope"], tick, t) for t in (tick - 1, tick, tick + 1)]
    capacity = []
    for slots in ([1, 2, 3], [1, 2], [1, 2, 3, 4], [0, 1, 2, 3]):
        for protect in (False, True):
            capacity.append(dict(slots=slots, protected=protect, **schedule(
                packet["work"], slots, packet["priority_reviewer"], protect)))
    return {"version": packet["version"], "source": digest(packet), "rules": revisions,
            "capacity": capacity, "supplied_offer": time_review(packet["volunteer"]),
            "rotation": [time_review(dict(packet["volunteer"], decision=answer, refusal_cost=cost))
                         for answer, cost in product(("yes", "no", None), (0, 60, None))],
            "permits_execution": False, "model_calls": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    try:
        print(json.dumps(run(load_packet(parser.parse_args().packet)), indent=2, sort_keys=True))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
