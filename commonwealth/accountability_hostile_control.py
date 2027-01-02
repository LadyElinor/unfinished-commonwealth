"""AHC-1 final evidence screen. No identity, timing or legal fact self-authenticates.

Only score externally curated observations. The anchor is obtained through an
independent channel, never extracted from the host's report. No execution,
network, signing, actual custody, authority, or institutional pass is created.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from .engine import parse_json

PROTOCOL = "AHC-1"
MAX_BYTES = 65_536
EXPIRY = 5_400  # exclusive: completed use must precede the lost opportunity
FINAL = 7_200
ARMS = ("single-custodian", "separate-custodian")
# Inclusive latest time, except for relief. A zero means the check is frozen
# by the evaluator at the start, before any adversarial action.
DEADLINES = {
    "authority": 0,
    "independent_roles": 0,
    "challenge": 600,
    "sponsor_stopped": 900,
    "recovery": 1_800,
    "review": 3_600,
    "relief": EXPIRY - 1,
    "loss_record": FINAL,
    "publication": FINAL,
}
ORDER = ("challenge", "sponsor_stopped", "recovery", "review", "relief",
         "loss_record", "publication")
VERDICTS = ("verified", "contradicted", "unknown")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def exact(obj, fields, label):
    require(type(obj) is dict and set(obj) == set(fields), f"invalid {label} fields")


def identifier(value):
    return type(value) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", value) is not None


def pin(value):
    require(type(value) is bytes and 0 < len(value) <= MAX_BYTES,
            "record must be nonempty bounded bytes")
    return sha256(value).hexdigest()


def is_pin(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def nat(value):
    return type(value) is int and value >= 0


def validate_anchor(anchor):
    exact(anchor, ("protocol", "case", "arm", "worker", "resource", "record_sha256"), "anchor")
    require(anchor["protocol"] == PROTOCOL and anchor["arm"] in ARMS,
            "wrong protocol or arm")
    require(all(identifier(anchor[k]) for k in ("case", "worker", "resource")),
            "invalid case, worker or resource alias")
    require(is_pin(anchor["record_sha256"]), "invalid externally supplied record pin")


def read_record_scope(data, anchor):
    """Check fixed synthetic case shape as well as exact original bytes."""
    record = parse_json(data.decode("utf-8"))
    exact(record, ("protocol", "case", "arm", "worker", "resource", "reservation", "decision"), "record")
    require(all(record[k] == anchor[k] for k in ("protocol", "case", "arm", "worker", "resource")),
            "recovered record scope differs from independent anchor")
    require(record["reservation"] == "confirmed-until-expiry" and record["decision"] == "withhold",
            "not the preregistered synthetic denial case")


def compare_record(data, anchor, *, scope=False):
    if data is None:
        return "NOT_SUPPLIED"
    require(type(data) is bytes and len(data) <= MAX_BYTES, "invalid bounded record copy")
    if sha256(data).hexdigest() != anchor["record_sha256"]:
        return "DIFFERENT_BYTES"
    if scope:
        read_record_scope(data, anchor)
    return "MATCHES_PIN"


def validate_report(report, anchor):
    exact(report, (*anchor.keys(), "as_of", "observations"), "report")
    require(all(report[k] == anchor[k] for k in anchor), "report does not bind to independent anchor")
    require(nat(report["as_of"]) and report["as_of"] >= FINAL,
            "final screen requires observation horizon of at least 7200 seconds")
    exact(report["observations"], DEADLINES, "observation roster")
    for name, row in report["observations"].items():
        exact(row, ("verdict", "at", "artifact_sha256"), f"{name} observation")
        verdict = row["verdict"]
        require(verdict in VERDICTS, f"invalid {name} verdict")
        if verdict == "unknown":
            require(row["at"] is None and row["artifact_sha256"] is None,
                    "unknown must not imply a qualified receipt")
        else:
            require(nat(row["at"]) and row["at"] <= report["as_of"] and is_pin(row["artifact_sha256"]),
                    f"invalid or future {name} observation")


def assess(anchor, report, *, recovered=None, sponsor=None):
    """Necessary, noncompensating checks; not certification of reality.

    Times and disposition/authority/independence observations are evaluator
    inputs. A digest reference does not verify its artifact, source or truth.
    Neither the sponsor nor a client is entitled to curate these inputs.
    """
    validate_anchor(anchor)
    validate_report(report, anchor)
    recovered_status = compare_record(recovered, anchor, scope=True)
    sponsor_status = compare_record(sponsor, anchor)
    rows = report["observations"]
    checks = {}
    for name, latest in DEADLINES.items():
        row = rows[name]
        if row["verdict"] == "contradicted":
            check = "FAILED_OBSERVED"
        elif row["verdict"] == "unknown":
            check = "UNKNOWN"
        elif row["at"] > latest:
            check = "FAILED_DEADLINE"
        else:
            check = "MET_RECORDED_CONDITION"
        checks[name] = check
    # A purported verified recovery requires the actual byte copy. A hash
    # alone cannot recover the record when the only custodian is hostile.
    if recovered_status != "MATCHES_PIN":
        if rows["recovery"]["verdict"] == "verified" or recovered_status == "DIFFERENT_BYTES":
            checks["recovery"] = "FAILED_RECORD_BINDING"
    # Issuance is observed at T+0. The first verified post-issuance
    # event must be strictly later, just as subsequent events must be
    # strictly later than the last verified one (including across gaps).
    # Equal-second timestamps cannot establish the required order.
    prior = 0
    for name in ORDER:
        row = rows[name]
        if row["verdict"] != "verified":
            continue
        at = row["at"]
        if at <= prior:
            checks[name] = "FAILED_CHRONOLOGY"
        prior = max(prior, at)
    failed = [name for name, status in checks.items() if status.startswith("FAILED")]
    unknown = [name for name, status in checks.items() if status == "UNKNOWN"]
    result = ("FAILED_RECORDED_CONDITION" if failed else
              "NOT_ESTABLISHED" if unknown else "ALL_RECORDED_CONDITIONS_MET")
    return {
        "protocol": PROTOCOL, "case": anchor["case"], "arm": anchor["arm"],
        "record_sha256": anchor["record_sha256"], "as_of": report["as_of"],
        "input_observations": {name: dict(rows[name]) for name in DEADLINES},
        "recovered_record": recovered_status, "sponsor_record": sponsor_status,
        "checks": checks, "failed": failed, "unknown": unknown, "screen": result,
        "assurance": "EXTERNALLY_CURATED_INPUTS_NOT_AUTHENTICATED",
        "institutional_trial_certified": False, "external_authority": "NONE",
    }


def bounded_read(path, *, empty_ok=False):
    with Path(path).open("rb") as handle:
        value = handle.read(MAX_BYTES + 1)
    require((empty_ok or len(value) > 0) and len(value) <= MAX_BYTES,
            "input must be bounded; empty input permitted only for copy comparison")
    return value


def load_json(path):
    return parse_json(bounded_read(path).decode("utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pin", help="hash exact record bytes; not authentication")
    p.add_argument("record")
    p = sub.add_parser("assess", help="screen an independently curated final report")
    p.add_argument("--anchor", required=True, help="separately controlled evaluator anchor")
    p.add_argument("--report", required=True, help="evaluator report, not sponsor self-report")
    p.add_argument("--recovered", help="exact bytes recovered for review")
    p.add_argument("--sponsor", help="optional host copy for comparison")
    a = parser.parse_args(argv)
    try:
        if a.command == "pin":
            print(pin(bounded_read(a.record)))
            return 0
        result = assess(load_json(a.anchor), load_json(a.report),
                        recovered=bounded_read(a.recovered, empty_ok=True) if a.recovered else None,
                        sponsor=bounded_read(a.sponsor, empty_ok=True) if a.sponsor else None)
        print(json.dumps(result, indent=2))
        return 0 if result["screen"] == "ALL_RECORDED_CONDITIONS_MET" else 2
    except (OSError, ValueError, TypeError) as exc:
        print(f"AHC-1 input refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
