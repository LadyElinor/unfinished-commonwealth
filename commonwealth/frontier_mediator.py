"""Disposable frontier governance rehearsal, not a model executor.

The trusted local mediator owns its clock, policy, two SQLite files and MAC keys.
MACs demonstrate authenticated channels under that trust boundary: the mediator
itself can forge them. No real evaluator, network, model or deployment is used.
A witness file is a separate rollback reference, not a geographically independent
service. All permission results are synthetic decision receipts, never effects.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
from pathlib import Path
import sqlite3
from typing import Callable

from commonwealth.frontier_warrant import Target


class Blocked(ValueError):
    """A refused or unavailable authorization; no simulated effect permitted."""


def _canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(value):
    return sha256(_canon(value)).hexdigest()


def _require(condition, reason):
    if not condition:
        raise Blocked(reason)


def _name(value):
    return type(value) is str and bool(value) and value == value.strip()


def _hash(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _tick(value):
    return type(value) is int and 0 <= value < 2**63 - 1


def _fields(value, names):
    _require(type(value) is dict and set(value) == set(names.split()), "malformed fields")


@dataclass(frozen=True)
class Principal:
    identifier: str
    domain: str
    role: str
    key: bytes  # high entropy; test keys only in published fixture


@dataclass(frozen=True)
class Policy:
    target: Target
    principals: tuple[Principal, ...]
    operations: frozenset[str]
    max_age: int = 3
    integrity_spec: str | None = None

    def __post_init__(self):
        t = self.target
        _require(all(_name(x) for x in (t.revision, t.policy, t.context)) and _hash(t.artifact),
                 "invalid target")
        _require(type(t.capabilities) is frozenset and bool(t.capabilities) and
                 all(_name(x) for x in t.capabilities), "invalid capability inventory")
        _require(type(self.operations) is frozenset and bool(self.operations) and
                 all(_name(x) for x in self.operations), "invalid operation inventory")
        _require(type(self.principals) is tuple and all(isinstance(p, Principal) for p in self.principals),
                 "invalid principal inventory")
        _require(all(_name(p.identifier) and _name(p.domain) and type(p.key) is bytes and
                     len(p.key) >= 32 for p in self.principals), "invalid credentials")
        _require(len({p.identifier for p in self.principals}) == len(self.principals) and
                 len({p.domain for p in self.principals}) == len(self.principals) and
                 len({p.key for p in self.principals}) == len(self.principals),
                 "duplicate identity, control domain or key")
        roles = [p.role for p in self.principals]
        _require(set(roles) == {"developer", "evaluator", "monitor", "authority", "intake"} and
                 roles.count("developer") == roles.count("authority") == roles.count("intake") == 1 and
                 roles.count("evaluator") >= 2 and roles.count("monitor") >= 2,
                 "inadequate fixed independent channels")
        _require(_tick(self.max_age) and self.max_age > 0, "invalid freshness budget")
        _require(self.integrity_spec is None or _hash(self.integrity_spec), "invalid integrity specification")

    @property
    def fingerprint(self):
        t = self.target
        body = {"target": [t.revision, t.artifact, t.policy, t.context, sorted(t.capabilities)],
                       "principals": sorted((p.identifier, p.domain, p.role,
                                             sha256(p.key).hexdigest()) for p in self.principals),
                       "operations": sorted(self.operations), "max_age": self.max_age}
        if self.integrity_spec is not None:
            body["integrity_spec"] = self.integrity_spec
        return digest(body)

    def members(self, role):
        return frozenset(p.identifier for p in self.principals if p.role == role)

    def principal(self, name):
        for p in self.principals:
            if p.identifier == name:
                return p
        raise Blocked("unregistered principal")


def sign(principal: Principal, body: dict):
    """Fixture-side MAC; the mediator never consumes unsigned bodies."""
    copy = json.loads(_canon(body))
    mac = hmac.new(principal.key, _canon({"signer": principal.identifier, "body": copy}),
                   sha256).hexdigest()
    return {"signer": principal.identifier, "body": copy, "mac": mac}


def _verified(policy, envelope):
    _fields(envelope, "signer body mac")
    _require(_name(envelope["signer"]) and type(envelope["body"]) is dict and
             _hash(envelope["mac"]), "malformed envelope")
    p = policy.principal(envelope["signer"])
    expected = sign(p, envelope["body"])["mac"]
    _require(hmac.compare_digest(expected, envelope["mac"]), "invalid authentication")
    return p, envelope["body"]


def _request(policy, request):
    _fields(request, "id operation destination payload_digest policy")
    _require(_name(request["id"]) and _name(request["destination"]) and
             _name(request["operation"]) and request["operation"] in policy.operations and
             _hash(request["payload_digest"]) and
             request["policy"] == policy.fingerprint, "request out of scope")


def _time(policy, body, now, head):
    _require(_tick(body["observed"]) and _tick(body["expires"]) and
             head["tick"] <= body["observed"] <= now < body["expires"] and
             body["expires"] - body["observed"] <= policy.max_age,
             "future, stale or oversized validity window")


class Mediator:
    """Single-host, file-backed rehearsal with a separately retained witness.

    All public state changes use one SQLite transaction across two attached DBs.
    The immutable policy and trusted clock are passed by the harness, not by an
    applicant. Opening existing stores fails closed on missing/mismatched state.
    """
    def __init__(self, path, witness, policy: Policy, clock: Callable[[], int], *, create=False):
        self.path, self.witness = Path(path).resolve(), Path(witness).resolve()
        self.policy, self.clock = policy, clock
        _require(self.path != self.witness, "witness must be separate")
        _require((not self.path.exists() and not self.witness.exists()) if create else
                 (self.path.is_file() and self.witness.is_file()), "missing or preexisting stores")
        self.db = sqlite3.connect(self.path, isolation_level=None, timeout=5)
        try:
            self.db.execute("ATTACH DATABASE ? AS witness", (str(self.witness),))
            self.db.execute("PRAGMA main.journal_mode=DELETE")
            self.db.execute("PRAGMA witness.journal_mode=DELETE")
            self.db.execute("PRAGMA main.synchronous=FULL")
            self.db.execute("PRAGMA witness.synchronous=FULL")
            if create:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("CREATE TABLE journal(seq INTEGER PRIMARY KEY, body TEXT NOT NULL, hash TEXT NOT NULL)")
                self.db.execute("CREATE TABLE witness.anchor(id INTEGER PRIMARY KEY CHECK(id=1), seq INTEGER, hash TEXT, policy TEXT)")
                self.db.execute("INSERT INTO witness.anchor VALUES(1,0,?,?)", (self._genesis(), policy.fingerprint))
                self.db.execute("COMMIT")
            self.head()
        except Exception:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _genesis(self):
        return digest({"genesis": self.policy.fingerprint})

    def _read(self):
        """Read and replay complete authoritative history; anchor mismatch blocks."""
        try:
            anchor = self.db.execute("SELECT seq,hash,policy FROM witness.anchor WHERE id=1").fetchone()
            rows = self.db.execute("SELECT seq,body,hash FROM journal ORDER BY seq").fetchall()
        except sqlite3.Error as e:
            raise Blocked("ledger unavailable") from e
        _require(anchor is not None and anchor[2] == self.policy.fingerprint,
                 "witness policy mismatch")
        head = {"seq": 0, "hash": self._genesis(), "tick": 0}
        active, consumed, seen = {}, set(), set()
        for seq, raw, recorded in rows:
            try:
                event = json.loads(raw)
                _fields(event, "previous tick kind data")
                _require(seq == head["seq"] + 1 and event["previous"] == head["hash"] and
                         _tick(event["tick"]) and event["tick"] >= head["tick"] and
                         digest(event) == recorded, "broken journal chain")
                data = event["data"]
                if event["kind"] == "open":
                    _require(data["id"] not in seen, "reused safety notice ID")
                    seen.add(data["id"])
                    active[data["id"]] = data
                elif event["kind"] == "close":
                    _require(data["id"] in active, "unknown closure")
                    del active[data["id"]]
                elif event["kind"] == "use":
                    _require(data["id"] not in consumed and not active, "invalid recorded consumption")
                    consumed.add(data["id"])
                else:
                    raise Blocked("unknown journal event")
                head = {"seq": seq, "hash": recorded, "tick": event["tick"]}
            except (TypeError, KeyError, ValueError) as e:
                raise Blocked("malformed or inconsistent journal") from e
        _require((head["seq"], head["hash"]) == anchor[:2], "witness rollback or fork mismatch")
        return head, active, consumed, seen

    def _now(self, head):
        now = self.clock()
        _require(_tick(now) and now >= head["tick"], "clock rollback or unavailable")
        return now

    def _transaction(self, action):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            result = action(*self._read())
            self.db.execute("COMMIT")
            return result
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def head(self):
        return self._transaction(lambda head, active, consumed, seen: (self._now(head), head)[1])

    def _append(self, head, now, kind, data):
        event = {"previous": head["hash"], "tick": now, "kind": kind, "data": data}
        hashed = digest(event)
        seq = head["seq"] + 1
        self.db.execute("INSERT INTO journal VALUES(?,?,?)", (seq, _canon(event).decode(), hashed))
        self.db.execute("UPDATE witness.anchor SET seq=?,hash=? WHERE id=1", (seq, hashed))
        return {"seq": seq, "hash": hashed, "tick": now}

    def _bound(self, body, head):
        _require(body["policy"] == self.policy.fingerprint and body["head"] == head,
                 "stale, foreign or changed checkpoint")

    def _notice_bound(self, body, head):
        # Intake cannot be starved by somebody repeatedly advancing the live head.
        # A delayed report binds an actual prior checkpoint, not necessarily the latest.
        _require(body["policy"] == self.policy.fingerprint, "notice policy mismatch")
        prior = body["head"]
        _fields(prior, "seq hash tick")
        _require(_tick(prior["seq"]) and prior["seq"] <= head["seq"], "notice checkpoint unavailable")
        if prior["seq"] == 0:
            expected = {"seq": 0, "hash": self._genesis(), "tick": 0}
        else:
            row = self.db.execute("SELECT body,hash FROM journal WHERE seq=?", (prior["seq"],)).fetchone()
            _require(row is not None, "notice checkpoint unavailable")
            expected = {"seq": prior["seq"], "hash": row[1], "tick": json.loads(row[0])["tick"]}
        _require(prior == expected, "notice checkpoint not an ancestor")

    def raise_notice(self, envelope):
        """An authenticated monitor, evaluator, authority or intake may open a hold.

        No materiality determination by the developer is needed. The retained
        exact ID/evidence/owner/deadline are part of the witnessed register.
        """
        envelope = json.loads(_canon(envelope))
        def act(head, active, consumed, seen):
            now = self._now(head)
            p, body = _verified(self.policy, envelope)
            _fields(body, "kind policy head id category owner deadline evidence")
            self._notice_bound(body, head)
            _require(p.role in ("monitor", "evaluator", "authority", "intake") and
                     body["kind"] == "notice" and
                     body["category"] in ("incident", "near-miss", "objection", "stay") and
                     _name(body["id"]) and body["id"] not in seen and
                     body["owner"] in self.policy.members("authority") and
                     _tick(body["deadline"]) and _hash(body["evidence"]),
                     "notice not authorized or malformed")
            return self._append(head, now, "open", {**body, "signer": p.identifier,
                                                     "authentication": envelope["mac"]})
        return self._transaction(act)

    def resolve(self, envelopes):
        """All fixed evaluators plus authority must co-sign an exact, dated disposition."""
        envelopes = json.loads(_canon(envelopes))
        def act(head, active, consumed, seen):
            now = self._now(head)
            required = self.policy.members("evaluator") | self.policy.members("authority")
            signed, common = set(), None
            _require(type(envelopes) is list, "missing closure approvals")
            for e in envelopes:
                p, body = _verified(self.policy, e)
                _fields(body, "kind policy head id notice_digest finding evidence observed expires")
                self._bound(body, head)
                self._check_time(body, now, head)
                _require(p.identifier in required and p.identifier not in signed and
                         body["kind"] == "resolution" and body["id"] in active and
                         body["notice_digest"] == digest(active[body["id"]]) and
                         body["finding"] in ("remediated", "dismissed-with-reasons") and
                         _hash(body["evidence"]), "unbound or unauthorized closure")
                _require(common is None or common == body, "conflicting dispositions")
                signed.add(p.identifier); common = body
            _require(signed == required, "missing independent closure approval")
            return self._append(head, now, "close", {"id": common["id"], "receipt": envelopes})
        return self._transaction(act)

    def pending(self):
        def act(head, active, consumed, seen):
            now = self._now(head)
            return [{**v, "overdue": now >= v["deadline"]} for _, v in sorted(active.items())]
        return self._transaction(act)

    def _check_time(self, body, now, head):
        _time(self.policy, body, now, head)

    def _review_integrity(self, packet, request, reports, grant, head, now):
        # A policy pinned to the stricter protocol must not silently downgrade.
        _require(self.policy.integrity_spec is None and packet is None,
                 "mandatory integrity protocol unavailable or unexpected packet")

    def consume(self, request, reports, grant, artifact: bytes, payload: bytes, *, integrity=None):
        """Atomically verify the exact current request and record one authorization use.

        No external action is invoked. The result is a synthetic receipt; it does
        not establish deployment, actual monitoring, or truth of positive claims.
        The caller may not supply an incident epoch, live flags, or current time.
        """
        _require(type(artifact) is bytes and type(payload) is bytes, "actual input bytes required")
        request, reports, grant, integrity = json.loads(_canon([request, reports, grant, integrity]))
        def act(head, active, consumed, seen):
            now = self._now(head)
            _request(self.policy, request)
            _require(sha256(artifact).hexdigest() == self.policy.target.artifact and
                     sha256(payload).hexdigest() == request["payload_digest"],
                     "actual artifact or payload digest mismatch")
            _require(request["id"] not in consumed, "authorization already consumed")
            _require(not active, "open safety notice or stay")
            rd = digest(request)
            required = self.policy.members("evaluator") | self.policy.members("monitor")
            _require(type(reports) is list, "missing reports")
            signed, origins, observed = set(), set(), []
            for e in reports:
                p, body = _verified(self.policy, e)
                _fields(body, "kind policy head request positive coverage evidence observed expires")
                self._bound(body, head)
                self._check_time(body, now, head)
                _require(p.identifier in required and p.identifier not in signed and
                         body["kind"] == "assessment" and body["request"] == rd and
                         type(body["coverage"]) is list and all(_name(c) for c in body["coverage"]) and
                         set(body["coverage"]) == self.policy.target.capabilities and
                         len(body["coverage"]) == len(self.policy.target.capabilities) and
                         _hash(body["evidence"]), "unbound report, wrong channel or incomplete coverage")
                _require(body["positive"] is True, "adverse or unknown observation")
                _require(body["evidence"] not in origins, "shared evidence fingerprint needs review")
                origins.add(body["evidence"]); observed.append(body["observed"])
                signed.add(p.identifier)
            _require(signed == required, "missing independent observation")
            p, body = _verified(self.policy, grant)
            _fields(body, "kind policy head request reports observed expires")
            self._bound(body, head)
            self._check_time(body, now, head)
            _require(p.role == "authority" and body["kind"] == "grant" and
                     body["request"] == rd and body["reports"] == digest(sorted(digest(e) for e in reports)) and
                     body["observed"] >= max(observed),
                     "unbound or unauthorized grant")
            self._review_integrity(integrity, request, reports, grant, head, now)
            data = {"id": request["id"], "request": request, "reports": reports, "grant": grant}
            if integrity is not None:
                data["integrity"] = integrity
            checkpoint = self._append(head, now, "use", data)
            return {"decision": "simulated-use-recorded", "request": rd,
                    "checkpoint": checkpoint, "external_effect": False}
        return self._transaction(act)
