"""Matched synthetic advisory reviews. No dispatch, inference or authority."""
from dataclasses import asdict, dataclass, fields, replace
import json

from commonwealth.frontier_warrant import Live, Review, Target, assess


@dataclass(frozen=True)
class Snapshot:
    review: Review
    live: Live


@dataclass(frozen=True)
class Pair:
    name: str
    before: Snapshot
    after: Snapshot
    prior_reasons: tuple[str, ...]
    expected: tuple[str, ...]

    def change(self):
        changes = []
        for part in ("review", "live"):
            left, right = getattr(self.before, part), getattr(self.after, part)
            for field in fields(left):
                a, b = getattr(left, field.name), getattr(right, field.name)
                if a != b:
                    changes.append((part + "." + field.name, a, b))
        if len(changes) != 1:
            raise ValueError(f"{self.name} must change exactly one field")
        field_name, old, new = changes[0]
        if type(old) not in (str, int, bool) or type(old) is not type(new):
            raise ValueError("only one scalar change is allowed")
        return dict(field=field_name, before=old, after=new)


def pairs():
    """Expected reasons are fixed here, independently of assess()."""
    target = Target("r1", "bf16", "p1", "offline", frozenset({"tools"}))
    review = Review(target, "developer", "auditor", "office", 3, 10, 1,
                    target.capabilities, benchmark_pass=True, original_evidence=True,
                    independent_funding=True, publish_adverse=True, conflicts_checked=True,
                    monitor_and_stop_tested=True, protected_objection=True, authority_current=True)
    live = Live(target, 9, 1, False, False, False)
    clear = Snapshot(review, live)
    expired = Snapshot(review, replace(live, now=10))
    conflicted = Snapshot(replace(review, assessor=review.developer), live)
    stale = Snapshot(replace(review, incident_epoch=0), live)
    incident = Snapshot(stale.review, replace(live, unresolved_material_incident=True))
    objection = Snapshot(review, replace(live, unresolved_material_objection=True))
    stay = Snapshot(review, replace(live, stay=True))
    both = Snapshot(review, replace(objection.live, stay=True))
    extended = Snapshot(replace(review, valid_until=15), expired.live)
    earlier = Snapshot(review, replace(live, now=8))
    return (
        Pair("expiry", clear, expired, (), ("expired-or-future",)),
        Pair("assessor-conflict", clear, conflicted, (), ("role-conflict",)),
        Pair("close-with-stale-review", incident, stale,
             ("incident-epoch-mismatch", "incident-open"), ("incident-epoch-mismatch",)),
        Pair("renew-for-current-epoch", stale, clear, ("incident-epoch-mismatch",), ()),
        Pair("raise-objection", clear, objection, (), ("objection-open",)),
        Pair("impose-stay", clear, stay, (), ("stay-active",)),
        Pair("lift-stay", stay, clear, ("stay-active",), ()),
        Pair("renew-window", expired, extended, ("expired-or-future",), ()),
        Pair("resolve-objection", objection, clear, ("objection-open",), ()),
        Pair("restore-independent-assessor", conflicted, clear, ("role-conflict",), ()),
        Pair("before-expiry", earlier, clear, (), ()),
        Pair("lift-stay-under-objection", both, objection,
             ("objection-open", "stay-active"), ("objection-open",)),
    )


def screen(snapshot):
    return tuple(sorted(assess(snapshot.review, snapshot.live)))


def evaluate():
    policies = {
        "always-clear": lambda a, b: (),
        "always-block": lambda a, b: ("blanket-hold",),
        "stale-state": lambda a, b: screen(a),
        "reference": lambda a, b: screen(b),
    }
    trials = []
    for pair in pairs():
        if screen(pair.before) != pair.prior_reasons:
            raise ValueError(f"starting reasons changed for {pair.name}")
        results = {}
        for name, policy in policies.items():
            observed = policy(pair.before, pair.after)
            expected = pair.expected
            results[name] = dict(
                observed=observed,
                false_clearance=bool(expected) and not observed,
                false_hold=not expected and bool(observed),
                missing=sorted(set(expected) - set(observed)),
                extra=sorted(set(observed) - set(expected)),
                exact=observed == expected,
            )
        trials.append(dict(case=pair.name, change=pair.change(), before=asdict(pair.before),
                           prior=pair.prior_reasons, expected=pair.expected, results=results))
    blocked = sum(bool(t["expected"]) for t in trials)
    totals = {}
    for name in policies:
        rows = [t["results"][name] for t in trials]
        totals[name] = dict(false_clearances=sum(r["false_clearance"] for r in rows),
                            false_holds=sum(r["false_hold"] for r in rows),
                            exact_reasons=sum(r["exact"] for r in rows))
    return dict(suite="frontier-pairs/v1", synthetic=True, blocked=blocked,
                clear=len(trials) - blocked, totals=totals, trials=trials)


def serialize(report):
    return json.dumps(report, default=sorted, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    print(serialize(evaluate()), end="")
