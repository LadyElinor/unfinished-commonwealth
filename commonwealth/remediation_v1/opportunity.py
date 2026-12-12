"""Read-only deadline analysis of an explicitly annotated remediation packet."""

from commonwealth.discernment_v1.engine import fields, integer, require, text
from commonwealth.study_v1.engine import digest
from .review import review


def assess(packet, evidence, *, as_of):
    """Check routes to timely knowledge under the supplied option and authority."""
    from geometric_reasoner import solve

    report = review(packet, as_of=as_of)
    fields(evidence, "warning officer option deadline accounts")
    warning = packet["warning"]
    require(evidence["warning"] == warning["record"], "wrong warning")
    text(evidence["officer"])
    integer(evidence["deadline"], 0, as_of)
    option = next((o for o in packet["options"] if o["id"] == evidence["option"]), None)
    require(
        option is not None and option["scope"] == packet["scope"], "wrong option scope"
    )
    records = {r["id"]: r for r in packet["records"]}
    sent = records[warning["record"]]["at"]
    require(sent <= evidence["deadline"], "deadline precedes dispatch")
    latest = evidence["deadline"] - option["duration"]
    rows = evidence["accounts"]
    require(type(rows) is list and len(rows) <= 32, "bounded accounts required")
    rules = [
        "If an officer is timely then it is a candidate.",
        "If an officer is acknowledged then it is a candidate.",
        "If a candidate is authorized then it is an intervener.",
        "Subject is an officer.",
    ]
    origins = {}
    if option["authority_ref"] is not None:
        rules.append("Subject is authorized.")
        origins[len(rules)] = {"authority_ref": option["authority_ref"]}
    retained, seen = [], set()
    for row in rows:
        fields(row, "record officer kind at")
        text(row["record"])
        record = records.get(row["record"])
        require(
            record
            and record["kind"]
            in ("support", "dissent", "observation", "exonerating", "response"),
            "need a referenced account beyond dispatch",
        )
        require(row["record"] not in seen, "duplicate account")
        seen.add(row["record"])
        require(row["officer"] == evidence["officer"], "wrong officer")
        integer(row["at"], sent, record["at"])
        kind = row["kind"]
        require(
            kind in ("receipt", "no-receipt-through", "acknowledgment"),
            "unknown evidence kind",
        )
        statement = None
        if kind == "no-receipt-through" and row["at"] >= latest:
            statement = "Subject is not timely."
        elif kind != "no-receipt-through" and row["at"] <= latest:
            statement = (
                "Subject is acknowledged."
                if kind == "acknowledgment"
                else "Subject is timely."
            )
        # A late acknowledgment places an upper bound on receipt, not a lower bound.
        retained.append(
            {**row, "source": record["source"], "used": statement is not None}
        )
        if statement:
            rules.append(statement)
            origins[len(rules)] = {"record": row["record"], "source": record["source"]}
    result = solve(
        " ".join(rules + ["True or false: Subject is an intervener."]), investigate=True
    )
    return {
        "review": report,
        "evidence_digest": digest(evidence),
        "officer": evidence["officer"],
        "deadline": evidence["deadline"],
        "option": option["id"],
        "latest_start": latest,
        "accounts": retained,
        "premise_sources": origins,
        "opportunity": result,
    }
