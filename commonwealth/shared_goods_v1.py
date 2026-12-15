"""Read-only review of a proposed shared activity on one synthetic day."""

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.outcomes_v1 import temporal_autonomy

DAY = 1440


def _spans(rows):
    require(type(rows) is list and len(rows) <= 64, "bounded intervals required")
    spans = set()
    for row in rows:
        require(type(row) is list and len(row) == 2, "need start and end")
        start, end = row
        integer(start, 0, DAY - 1)
        integer(end, start + 1, DAY)
        spans.update(range(start, end))
    return spans


def _time(free, start, end):
    # Convert missing minutes back to disjoint intervals for the existing time review.
    blocked = []
    for minute in range(start, end):
        if minute not in free:
            offset = minute - start
            if blocked and blocked[-1][1] == offset:
                blocked[-1][1] += 1
            else:
                blocked.append([offset, offset + 1])
    return temporal_autonomy({"minutes": end - start, "unavailable": blocked})


def _flag(value):
    require(value is None or type(value) is bool, "expected boolean or null")


def burden_path(steps, path):
    """Count work by bearer. Keep credits and labor in different units."""
    require(type(path) is list and 0 < len(path) <= 64, "invalid path")
    paid, unpaid, credits = {}, {}, 0
    seen = set()
    for key in path:
        text(key)
        require(key in steps and key not in seen, "unknown or duplicate task")
        seen.add(key)
        row = steps[key]
        fields(row, "party minutes credits paid")
        party = row["party"]
        text(party)
        require(party == party.strip(), "ambiguous party")
        require(type(row["paid"]) is bool, "specify who was paid")
        integer(row["minutes"], 0, DAY)
        integer(row["credits"], 0, 10**6)
        ledger = paid if row["paid"] else unpaid
        ledger[party] = ledger.get(party, 0) + row["minutes"]
        credits += row["credits"]
    return {"tasks": list(path), "credits": credits, "paid_minutes": paid,
            "unpaid_minutes": unpaid}


def shared_opportunity(readers, mode, start, duration, minimum, ready, cover=None):
    """Intersect free minutes before finding a continuous stretch.

    Null access or consent never establishes participation. The time calculation
    is conditional on the venue working, independent of willingness to attend.
    """
    require(mode in ("room", "remote", "delivery"), "unexpected mode")
    integer(start, 0, DAY - 1)
    integer(duration, 1, DAY - start)
    integer(minimum, 1, duration)
    _flag(ready)
    require(type(readers) is dict and 2 <= len(readers) <= 32, "need a bounded group")
    end = start + duration
    shared = set(range(start, end))
    relief = set()
    if cover is not None:
        fields(cover, "reader start minutes accepted confirmed")
        text(cover["reader"])
        require(cover["reader"] in readers, "unknown recipient of relief")
        integer(cover["start"], 0, DAY - 1)
        integer(cover["minutes"], 1, DAY - cover["start"])
        _flag(cover["accepted"])
        _flag(cover["confirmed"])
        if cover["accepted"] and cover["confirmed"]:
            relief = set(range(cover["start"], cover["start"] + cover["minutes"]))
    people = {}
    reasons = []
    if mode == "delivery":
        reasons.append("no-session")
    elif ready is not True:
        reasons.append("access-unknown" if ready is None else "access-blocked")
    if cover is not None and not relief:
        states = (cover["accepted"], cover["confirmed"])
        reasons.append("support-unavailable" if False in states else "support-unconfirmed")
    complete = True
    for name, reader in readers.items():
        text(name)
        require(name == name.strip(), "ambiguous reader")
        fields(reader, "account has_book busy on_call choices")
        if reader["account"] is not None:
            text(reader["account"])
        _flag(reader["has_book"])
        fields(reader["choices"], "room remote")
        for choice in reader["choices"].values():
            require(choice in ("yes", "no", None), "unknown choice")
        busy, care = (None if reader[key] is None else _spans(reader[key])
                      for key in ("busy", "on_call"))
        available = None
        if mode != "delivery":
            if busy is None or care is None:
                complete = False
                reasons.append(name + ":schedule-unknown")
            else:
                if cover and cover["reader"] == name:
                    care -= relief
                free = set(range(start, end)) - busy - care
                shared &= free
                available = _time(free, start, end)
        choice = reader["choices"].get(mode)
        if mode != "delivery" and choice != "yes":
            reasons.append(name + (":declined" if choice == "no" else ":choice-unknown"))
        people[name] = {"time": available,
                        "choice": choice, "book_before": reader["has_book"]}
    window = _time(shared, start, end) if complete and mode != "delivery" else None
    if window and window["longest"] < minimum:
        reasons.append("insufficient-overlap")
    return {"readers": people, "common_time": window, "barriers": reasons,
            "opportunity_supported": not reasons, "participation_observed": None}
