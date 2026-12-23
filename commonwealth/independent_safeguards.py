"""Advisory corroboration with externally pinned, role-separated evidence.

A pin is an expected SHA-256 digest from a protected intake, NOT a signature,
a proof of independence, or a proof that a reported event occurred. The policy
must be obtained independently of the institution and of submitted journals.
"""
from dataclasses import dataclass
from hashlib import sha256
import json

ROLES = {
    "coercion": ("participant-controlled channel", "independent safety observation"),
    "capture": ("appointment and control registry", "independent conflict review"),
    "public_claim": ("primary proposition evidence", "independent validation"),
    "dependent_cost": ("independent affected-person discovery", "protected-cost reconciliation"),
    "fulfillment": ("beneficiary or protected representative", "independent delivery ledger"),
}


def nat(x):
    return type(x) is int and x >= 0


def ids(x):
    return type(x) is tuple and all(nat(i) for i in x)


def digest_ok(x):
    return type(x) is str and len(x) == 64 and all(c in "0123456789abcdef" for c in x)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class Target:
    kind: str
    key: tuple[int, ...]
    payload: str

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in ROLES or not ids(self.key) or not self.key or not digest_ok(self.payload):
            raise ValueError("invalid target")

    def wire(self):
        return [self.kind, self.key, self.payload]


@dataclass(frozen=True)
class Observation:
    target: Target
    tick: int
    verdict: int  # 0 unresolved, 1 supports, 2 opposes
    record: str  # digest of the channel-specific observation artifact

    def __post_init__(self):
        if type(self.target) is not Target or not nat(self.tick) or not nat(self.verdict) or self.verdict > 2 or not digest_ok(self.record):
            raise ValueError("invalid observation")


@dataclass(frozen=True)
class Journal:
    source: int
    rows: tuple[Observation, ...]

    def __post_init__(self):
        if not nat(self.source) or type(self.rows) is not tuple or not all(type(r) is Observation for r in self.rows):
            raise ValueError("invalid journal")

    def pin(self):
        return digest(["independent-safeguards/v1", self.source,
                       [[r.target.wire(), r.tick, r.verdict, r.record] for r in self.rows]])


@dataclass(frozen=True)
class Channel:
    source: int
    role: int
    roots: tuple[int, ...]
    controllers: tuple[int, ...]
    pin: str
    issued: int
    expires: int

    def __post_init__(self):
        if not all(nat(n) for n in (self.source, self.role, self.issued, self.expires)) or not ids(self.roots) or not ids(self.controllers) or not digest_ok(self.pin):
            raise ValueError("invalid channel")


@dataclass(frozen=True)
class Policy:
    target: Target
    reviewed_lineage: tuple[int, ...]
    channels: tuple[Channel, ...]
    carried: tuple[str, ...] = ()  # prior unresolved finding digests

    def __post_init__(self):
        if type(self.target) is not Target or not ids(self.reviewed_lineage) or type(self.channels) is not tuple or not all(type(c) is Channel for c in self.channels) or type(self.carried) is not tuple or not all(digest_ok(d) for d in self.carried):
            raise ValueError("invalid policy")

    def pin(self):
        return digest(["safeguard-policy/v1", self.target.wire(), self.reviewed_lineage,
                       [[c.source, c.role, c.roots, c.controllers, c.pin, c.issued, c.expires]
                        for c in self.channels], self.carried])


@dataclass(frozen=True)
class Row:
    source: int
    role: int
    roots: tuple[int, ...]
    controllers: tuple[int, ...]
    admitted: bool
    verdicts: tuple[int, ...]

    def __post_init__(self):
        if not nat(self.source) or not nat(self.role) or not ids(self.roots) or not ids(self.controllers) or type(self.admitted) is not bool or not ids(self.verdicts):
            raise ValueError("invalid projected row")

    @property
    def lineage(self):
        return frozenset((*self.roots, *self.controllers))


def problems(reviewed_lineage, rows):
    """Finite decision kernel; mirrored in Lean. Nothing here grants authority."""
    if not ids(reviewed_lineage) or type(rows) is not tuple or not all(type(r) is Row for r in rows):
        raise ValueError("invalid projection")
    reasons = []
    if not reviewed_lineage:
        reasons.append("unknown_reviewed_lineage")
    if not {0, 1}.issubset({r.role for r in rows}):
        reasons.append("missing_role")
    for r in rows:
        if r.role not in (0, 1) or not r.roots or not r.controllers:
            reasons.append("unknown_channel_lineage_or_role")
        if r.lineage.intersection(reviewed_lineage):
            reasons.append("reviewed_control_overlap")
        if not r.admitted:
            reasons.append("unadmitted_journal")
        if not r.verdicts or any(v != 1 for v in r.verdicts):
            reasons.append("unresolved_or_adverse")
    for i, r in enumerate(rows):
        for s in rows[i+1:]:
            if r.source == s.source or r.lineage.intersection(s.lineage):
                reasons.append("shared_source_or_lineage")
    return tuple(dict.fromkeys(reasons))


def admission(now, issued, expires, scope_match, pin_match, separated_artifacts, carried_clear, ticks):
    """Pure precondition kernel; hash computations and registry discovery are external."""
    return (carried_clear and issued <= now < expires and pin_match and scope_match
            and separated_artifacts and all(issued <= tick <= now for tick in ticks))


def project(target, now, policy, journals, expected_policy_pin):
    """Turn exact pinned journals into the finite kernel's rows.

    One current pin per pre-enrolled channel; exact collection, no dropping or
    substitution. Negative and unresolved observations in the pinned history
    remain blockers, even if followed by a positive. A new epoch requires
    external carry-forward of outstanding material objections.
    """
    if type(target) is not Target or not nat(now) or type(policy) is not Policy or type(journals) is not tuple or not all(type(j) is Journal for j in journals):
        raise ValueError("invalid review")
    if not digest_ok(expected_policy_pin) or policy.pin() != expected_policy_pin or policy.target != target:
        return None
    if (len({j.source for j in journals}) != len(journals)
            or {j.source for j in journals} != {c.source for c in policy.channels}):
        return None
    by_source = {j.source: j for j in journals}
    # Same artifact re-used across source paths is not a second observation.
    origins = {}
    for j in journals:
        for r in j.rows:
            origins.setdefault(r.record, set()).add(j.source)
    rows = []
    for c in policy.channels:
        j = by_source[c.source]
        admitted = admission(now, c.issued, c.expires,
                             all(r.target == target for r in j.rows), j.pin() == c.pin,
                             all(len(origins[r.record]) == 1 for r in j.rows),
                             not policy.carried, tuple(r.tick for r in j.rows))
        rows.append(Row(c.source, c.role, c.roots, c.controllers, admitted,
                        tuple(r.verdict for r in j.rows)))
    return tuple(rows)


def review(target, now, policy, journals, expected_policy_pin):
    """Return blockers, not authorization. An empty tuple means conditional pass."""
    rows = project(target, now, policy, journals, expected_policy_pin)
    return ("anchor_scope_or_journal_set_mismatch",) if rows is None else problems(policy.reviewed_lineage, rows)


@dataclass(frozen=True)
class CostLine:
    key: tuple[int, int, int]  # opaque beneficiary, obligation, resource/unit
    required: int
    available: int
    allocation: int  # independently checked earmarked allocation identity

    def __post_init__(self):
        if not nat(self.allocation) or not ids(self.key) or len(self.key) != 3 or not nat(self.required) or not nat(self.available):
            raise ValueError("invalid protected cost line")


@dataclass(frozen=True)
class CostPlan:
    # Discovery roster and coverage must be separately checked by the enrolled
    # roles. IDs should be scoped opaque references, not personal identifiers.
    roster: tuple[tuple[int, int, int], ...]
    lines: tuple[CostLine, ...]
    record: str

    def __post_init__(self):
        if (type(self.roster) is not tuple or any(not ids(k) or len(k) != 3 for k in self.roster)
                or type(self.lines) is not tuple or any(type(l) is not CostLine for l in self.lines)
                or not digest_ok(self.record)):
            raise ValueError("invalid cost plan")

    def complete(self):
        keys = [l.key for l in self.lines]
        return (len(set(self.roster)) == len(self.roster)
                and len(set(keys)) == len(keys) and set(keys) == set(self.roster)
                and len({l.allocation for l in self.lines}) == len(self.lines)
                and all(0 < l.required <= l.available for l in self.lines))

    def payload(self):
        return digest(["protected-cost/v1", sorted(self.roster),
                       sorted([l.key, l.required, l.available, l.allocation] for l in self.lines), self.record])


@dataclass(frozen=True)
class Delivery:
    # Units and exact obligation/delivery evidence are bound into the payload.
    # 'received' means observed delivery, not a promised or sent amount.
    resource: int
    required: int
    received: int
    obligation_record: str
    delivery_record: str

    def __post_init__(self):
        if not all(nat(n) for n in (self.resource, self.required, self.received)) or not all(
                digest_ok(d) for d in (self.obligation_record, self.delivery_record)):
            raise ValueError("invalid delivery")

    def complete(self):
        return 0 < self.required <= self.received

    def payload(self):
        return digest(["observed-delivery/v1", self.resource, self.required, self.received,
                       self.obligation_record, self.delivery_record])
