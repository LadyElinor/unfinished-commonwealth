"""One local synthetic frontier run per SQLite file. No model or tool execution."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from cascade_participant import facts
from staged_review import exercise, score, unique

MODES = ("full", "latest", "handoff")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def request(public, mode, index, responses):
    step = public["steps"][index]
    view = {key: public[key] for key in ("suite", "rule", "allowed")}
    view.update(step)
    prior = public["steps"][:index]
    if mode == "full":
        view["history"] = [dict(event=s["event"], response=r)
                           for s, r in zip(prior, responses, strict=True)]
    elif mode == "handoff":
        view["summary"] = facts(s["event"] for s in prior)
    return encode(view)


def scripted(raw):
    with TemporaryDirectory() as tmp:
        child = Path(tmp) / "reader.py"
        child.write_bytes(Path(__file__).with_name("cascade_participant.py").read_bytes())
        return subprocess.run([sys.executable, "-I", "-S", str(child)], cwd=tmp,
                              input=raw.encode(), capture_output=True, timeout=10,
                              check=True).stdout.decode()


def append(db, seq, kind, body):
    # An insert must match the next exact position. Never update or upsert.
    with db:
        db.execute("INSERT INTO log VALUES (?, ?, ?)", (seq, kind, body))


def start(path, mode):
    if mode not in MODES:
        raise ValueError("unknown history policy")
    with Path(path).open("xb"):
        pass
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE log (seq INTEGER PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL)")
        for op in ("UPDATE", "DELETE"):
            db.execute(f"CREATE TRIGGER no_{op} BEFORE {op} ON log "
                       "BEGIN SELECT RAISE(ABORT, 'immutable turn'); END")
        db.execute("CREATE TRIGGER ordered BEFORE INSERT ON log "
                   "WHEN NEW.seq != (SELECT COUNT(*) FROM log) "
                   "BEGIN SELECT RAISE(ABORT, 'duplicate or skipped turn'); END")
        append(db, 0, "start", encode({"history": mode, "suite": exercise()["suite"],
                                       "harness": "cascade-local/v1",
                                       "revision": "scripted-facts/v1", "precision": "fixture"}))


def response(step, kind, body, allowed):
    if kind in ("timeout", "interrupted") and body == "":
        return {"id": step["id"], "labels": [kind]}
    if kind != "reply":
        raise ValueError("missing or unexpected response")
    row = json.loads(body, object_pairs_hook=unique)
    if (not isinstance(row, dict) or set(row) != {"id", "labels"} or row["id"] != step["id"]
            or not isinstance(row["labels"], list)
            or any(x not in allowed for x in row["labels"])
            or len(set(row["labels"])) != len(row["labels"])):
        raise ValueError("invalid or displaced reply")
    return row


def inspect(db):
    records = db.execute("SELECT seq, kind, body FROM log ORDER BY seq").fetchall()
    public = exercise()
    if not records or [r[0] for r in records] != list(range(len(records))):
        raise ValueError("missing record")
    _, kind, header = records[0]
    config = json.loads(header, object_pairs_hook=unique)
    if (kind != "start" or config.get("history") not in MODES or
            config != dict(history=config["history"], suite=public["suite"],
                           harness="cascade-local/v1", revision="scripted-facts/v1",
                           precision="fixture")):
        raise ValueError("bad run header")
    rows = []
    for i, step in enumerate(public["steps"]):
        seq = 1 + 2 * i
        raw = request(public, config["history"], i, rows)
        if seq == len(records):
            return records, "request", raw
        if records[seq] != (seq, "request", raw):
            raise ValueError("unexpected input at " + step["id"])
        if seq + 1 == len(records):
            return records, "pending", raw
        _, kind, body = records[seq + 1]
        rows.append(response(step, kind, body, public["allowed"]))
    report = score(dict(config, responses=rows))
    if len(records) == 1 + 2 * len(rows):
        return records, "score", encode(report)
    if len(records) != 2 + 2 * len(rows) or records[-1][1:] != ("score", encode(report)):
        raise ValueError("extra records or score mismatch")
    return records, "complete", report


def replay(path, receipt=None):
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        records, stage, report = inspect(db)
    if stage != "complete":
        raise ValueError("incomplete run")
    digest = sha256(encode(records).encode()).hexdigest()
    if receipt is not None and digest != receipt:
        raise ValueError("receipt mismatch")
    return dict(receipt=digest, report=report,
                requests=[body for _, kind, body in records if kind == "request"],
                outcomes=[(kind, body) for _, kind, body in records[2:-1:2]])


def run(path):
    """Resume a single-writer run. A pending request is never dispatched twice."""
    path = Path(path).resolve(strict=True)
    # A separate lock survives log commits and releases on process exit.
    with closing(sqlite3.connect(str(path) + ".lock", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        return _dispatch(path)


def _dispatch(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
        while True:
            records, stage, value = inspect(db)
            seq = len(records)
            if stage == "complete":
                break
            if stage == "pending":
                append(db, seq, "interrupted", "")
            elif stage == "score":
                append(db, seq, "score", value)
            else:
                append(db, seq, "request", value)
                try:
                    body = scripted(value)
                except subprocess.TimeoutExpired:
                    append(db, seq + 1, "timeout", "")
                else:
                    append(db, seq + 1, "reply", body)
    return replay(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("compare", "resume", "replay"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--receipt")
    args = parser.parse_args()
    if args.receipt is not None and args.operation != "replay":
        parser.error("a receipt is for replay only")
    if args.operation == "compare":
        args.path.mkdir(parents=True, exist_ok=False)
        for mode in MODES:
            path = args.path / (mode + ".sqlite")
            start(path, mode)
            result = run(path)
            print(encode(dict(mode=mode, receipt=result["receipt"],
                              exact=result["report"]["exact_steps"],
                              misses=[r for r in result["report"]["steps"] if not r["exact"]])))
    else:
        print(encode(run(args.path) if args.operation == "resume" else replay(args.path, args.receipt)))


if __name__ == "__main__":
    main()
