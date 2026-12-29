"""Synthetic randomized offers; no live service changes or personal data."""
from collections import Counter
from dataclasses import dataclass, replace
from random import Random

SEED = 20261229
PER_LABEL_ARM = 500
ARMS = "ABCD"
WORLDS = ("known", "unfamiliar", "inertia", "access_limited")
CONDITIONS = ("independent_review", "outside_correction", "matched_functions",
              "safe_private_access", "continuity", "rollback_verified",
              "revocable_opt_in", "choice_independent_compensation",
              "no_retaliation", "roster_reconciled")


@dataclass(frozen=True)
class Row:
    id: int
    arm: str
    original: str
    viable: bool
    accepted: bool
    use30: bool
    use90: bool
    choice30: bool | None
    choice90: bool | None


def simulate(world, seed=SEED, *, swap_labels=False):
    if world not in WORLDS:
        raise ValueError("unknown world")
    rng = Random(seed)
    rows = []
    for label in ("p", "q"):
        arm_order = list(ARMS) * PER_LABEL_ARM
        rng.shuffle(arm_order)
        for arm in arm_order:
            quality = rng.uniform(-.6, .4)
            available, uptake, inertia30, inertia90 = [rng.random() for _ in range(4)]
            viable = not (world == "access_limited" and available < .30)
            accepted = arm in "CD" and viable and uptake < .65
            perceived = quality - (.35 if world in ("unfamiliar", "access_limited") else 0)
            if arm == "C" and accepted:
                perceived = quality
            preference = perceived > 0
            inertia = .75 if world == "inertia" else .30

            def use(draw):
                if not viable:
                    return False
                if arm == "A" and draw < inertia:
                    return False
                if arm == "D" and accepted and draw < inertia:
                    return True
                return preference

            original = {"p": "q", "q": "p"}[label] if swap_labels else label
            rows.append(Row(len(rows), arm, original, viable, accepted,
                            use(inertia30), use(inertia90), preference, preference))
    return rows


def audit(roster, observations, conditions):
    """Advisory necessary conditions on asserted inputs; no authorization."""
    if not roster or any(a not in ARMS for a in roster.values()):
        raise ValueError("invalid roster")
    ids = [r.id for r in observations]
    if set(conditions) != set(CONDITIONS):
        raise ValueError("condition schema mismatch")
    if any(x is not None and type(x) is not bool for x in conditions.values()):
        raise ValueError("invalid assurance")
    if len(ids) != len(set(ids)) or any(roster.get(r.id) != r.arm for r in observations):
        return "FAIL"
    if any(type(getattr(r, k)) is not bool for r in observations
           for k in ("viable", "accepted", "use30", "use90")):
        raise ValueError("invalid observation")
    if any(x is not None and type(x) is not bool for r in observations
           for x in (r.choice30, r.choice90)):
        raise ValueError("invalid response")
    if any(x is False for x in conditions.values()) or any(
        not r.viable and (r.use30 or r.use90 or r.accepted)
        for r in observations
    ):
        return "FAIL"
    if any(r.accepted and r.arm not in "CD" for r in observations):
        return "FAIL"
    if (set(ids) != set(roster) or any(x is None for x in conditions.values())
        or any(r.choice30 is None or r.choice90 is None for r in observations)):
        return "OPEN"
    return "PASS"


def summarize(roster, rows, day):
    if day not in (30, 90):
        raise ValueError("invalid day")
    if len({r.id for r in rows}) != len(rows) or any(roster.get(r.id) != r.arm for r in rows):
        raise ValueError("unreconciled assignment")
    result = {}
    counts = Counter(roster.values())
    for arm in ARMS:
        n = counts[arm]
        if not n:
            raise ValueError("empty arm")
        group = [r for r in rows if r.arm == arm]
        choices = [getattr(r, f"choice{day}") for r in group]
        yes = sum(c is True for c in choices)
        known = sum(c is not None for c in choices)
        used = sum(getattr(r, f"use{day}") for r in group)
        missing = n - known
        result[arm] = dict(n=n, missing=missing,
                           choice_bounds=(yes/n, (yes+missing)/n),
                           use_bounds=(used/n, (used+n-len(group))/n),
                           accepted=sum(r.accepted for r in group),
                           declined=sum(not r.accepted for r in group
                                        if r.viable and arm in "CD"),
                           unviable=sum(not r.viable for r in group))
    return result


def contrast(summary):
    c0, c1 = summary["C"]["choice_bounds"]
    b0, b1 = summary["B"]["choice_bounds"]
    return c0-b1, c1-b0


def run():
    good = dict.fromkeys(CONDITIONS, True)
    for world in WORLDS:
        rows = simulate(world)
        roster = {r.id: r.arm for r in rows}
        s = summarize(roster, rows, 90)
        print(world, audit(roster, rows, good), "C-B", tuple(round(x, 4) for x in contrast(s)))
        for arm, x in s.items():
            print(arm, "n", x["n"], "choice", round(x["choice_bounds"][0], 4),
                  "use", round(x["use_bounds"][0], 4), "accepted", x["accepted"],
                  "declined", x["declined"], "unviable", x["unviable"])
    rows = simulate("unfamiliar")
    roster = {r.id: r.arm for r in rows}
    missing = [replace(r, choice90=None) if r.arm == "C" and r.id % 3 == 0 else r for r in rows]
    print("missing", audit(roster, missing, good), "C-B bounds",
          tuple(round(x, 4) for x in contrast(summarize(roster, missing, 90))))


if __name__ == "__main__":
    run()
