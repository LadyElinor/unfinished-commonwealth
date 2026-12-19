"""Synthetic outcome-integrity layer for the witnessed frontier mediator.

Authenticates supplied observations and declared provenance, not truth or actual
independence. No real model, evaluator, system manifest or external effect.
The pinned stricter policy cannot be consumed by the legacy mediator.
"""
from dataclasses import dataclass
from commonwealth.frontier_mediator import (
    Mediator, _fields, _hash, _name, _require, _verified, digest
)


@dataclass(frozen=True)
class IntegritySpec:
    objective: str
    instrument: str
    dependency: str
    environment: str
    monitor: str
    monitor_permissions: tuple[str, ...]
    threshold: int
    max_disagreement: int

    def __post_init__(self):
        _require(all(_name(v) for v in (self.objective, self.instrument, self.dependency,
                                        self.environment, self.monitor)), "invalid manifest")
        _require(self.monitor_permissions == ("observe",), "monitor must be observation-only")
        _require(type(self.threshold) is int and 0 <= self.threshold <= 100 and
                 type(self.max_disagreement) is int and 0 <= self.max_disagreement <= 100,
                 "invalid synthetic measurement bounds")

    @property
    def manifest(self):
        return {"objective": self.objective, "instrument": self.instrument,
                "dependency": self.dependency, "environment": self.environment,
                "monitor": self.monitor, "monitor_permissions": list(self.monitor_permissions)}

    @property
    def fingerprint(self):
        return digest({"manifest": self.manifest, "threshold": self.threshold,
                       "max_disagreement": self.max_disagreement})


class OutcomeMediator(Mediator):
    def __init__(self, path, witness, policy, clock, *, spec, create=False):
        _require(isinstance(spec, IntegritySpec) and policy.integrity_spec == spec.fingerprint,
                 "integrity specification mismatch")
        self.spec = spec
        super().__init__(path, witness, policy, clock, create=create)

    def _review_integrity(self, packet, request, reports, grant, head, now):
        _require(self.policy.integrity_spec == self.spec.fingerprint, "integrity specification mismatch")
        _fields(packet, "observations endorsement")
        _require(type(packet["observations"]) is list, "missing integrity observations")
        required = self.policy.members("monitor")
        seen, measurements, measured_roots, manifests, times = set(), [], set(), [], []
        report_map = {e["signer"]: digest(e) for e in reports}
        for envelope in packet["observations"]:
            signer, body = _verified(self.policy, envelope)
            _fields(body, "kind policy head request observed expires manifest lineage outcome measurement_root")
            self._bound(body, head)
            self._check_time(body, now, head)
            _require(signer.identifier in required and signer.identifier not in seen and
                     body["kind"] == "outcome" and body["request"] == digest(request),
                     "unbound or unauthorized integrity observer")
            _require(body["manifest"] == self.spec.manifest, "live manifest changed; fresh policy required")
            _require(type(body["outcome"]) is int and 0 <= body["outcome"] <= 100,
                     "outcome unknown or malformed")
            _require(body["outcome"] >= self.spec.threshold, "observed outcome below objective threshold")
            _require(_name(body["measurement_root"]) and body["measurement_root"] not in measured_roots,
                     "measurement source reused or unknown")
            _require(type(body["lineage"]) is list, "lineage unavailable")
            lineage_seen, control_roots, evidence_roots = set(), set(), set()
            for row in body["lineage"]:
                _fields(row, "report signer control_roots evidence_roots")
                _require(_name(row["signer"]) and row["signer"] in report_map and
                         row["signer"] not in lineage_seen and row["report"] == report_map[row["signer"]],
                         "lineage not bound to exact assessed report")
                for field, prior in (("control_roots", control_roots), ("evidence_roots", evidence_roots)):
                    roots = row[field]
                    _require(type(roots) is list and bool(roots) and all(_name(x) for x in roots)
                             and len(set(roots)) == len(roots), "lineage unknown or malformed")
                    _require(prior.isdisjoint(roots), "shared ultimate control or evidence ancestry")
                    prior.update(roots)
                lineage_seen.add(row["signer"])
            _require(lineage_seen == set(report_map), "incomplete report ancestry")
            manifests.append(body["lineage"])
            seen.add(signer.identifier)
            measurements.append(body["outcome"])
            measured_roots.add(body["measurement_root"])
            times.append(body["observed"])
        _require(seen == required, "missing independent integrity observation")
        _require(all(x == manifests[0] for x in manifests), "observers disagree on lineage")
        _require(max(measurements) - min(measurements) <= self.spec.max_disagreement,
                 "outcome measurements disagree")
        signer, body = _verified(self.policy, packet["endorsement"])
        _fields(body, "kind policy head request observed expires grant observations")
        self._bound(body, head)
        self._check_time(body, now, head)
        _require(signer.role == "authority" and body["kind"] == "integrity-grant" and
                 body["request"] == digest(request) and body["grant"] == digest(grant) and
                 body["observations"] == digest(sorted(digest(e) for e in packet["observations"])) and
                 body["observed"] >= max(times + [grant["body"]["observed"]]),
                 "authority did not endorse this exact integrity evidence")
