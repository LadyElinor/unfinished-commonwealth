"""Advisory public-commitment review; never creates execution authority.

All rosters, times, evidence and monetary flows are supplied. The model
does not authenticate them, price actual risks, interpret law or authorize
an ordinary commitment, guarantee, rescue or emergency action.
"""
from dataclasses import dataclass, replace
import json


def _name(value):
    if type(value) is not str or not value or value != value.strip():
        raise ValueError("canonical nonempty identifier required")


def _nat(value):
    if type(value) is not int or value < 0:
        raise ValueError("nonnegative integer required")


def _finding(value):
    if value is not None and type(value) is not bool:
        raise ValueError("expected true, false or unresolved")


def _flag(value):
    if type(value) is not bool:
        raise ValueError("explicit boolean required")


def _unique(values):
    if len(set(values)) != len(values):
        raise ValueError("duplicate identity")


@dataclass(frozen=True)
class Stage:
    workfront: str
    revision: str
    now: int
    required: tuple[str, ...]
    roster_complete: bool

    def __post_init__(self):
        _name(self.workfront)
        _name(self.revision)
        _nat(self.now)
        _flag(self.roster_complete)
        if type(self.required) is not tuple or not self.required:
            raise ValueError("nonempty prerequisite roster required")
        for item in self.required:
            _name(item)
        _unique(self.required)


@dataclass(frozen=True)
class Receipt:
    workfront: str
    revision: str
    condition: str
    available_at: int
    expires: int  # exclusive
    finding: bool | None
    independent_verified: bool

    def __post_init__(self):
        for item in (self.workfront, self.revision, self.condition):
            _name(item)
        _nat(self.available_at)
        _nat(self.expires)
        if self.expires <= self.available_at:
            raise ValueError("empty evidence window")
        _finding(self.finding)
        _flag(self.independent_verified)


def stage_findings(stage, receipts):
    """Keep conflicts explicit; neither forecasts nor other-stage evidence count."""
    result = {}
    for condition in stage.required:
        observed = {r.finding for r in receipts
                    if (r.workfront, r.revision, r.condition)
                    == (stage.workfront, stage.revision, condition)
                    and r.available_at <= stage.now < r.expires
                    and r.independent_verified and r.finding is not None}
        result[condition] = ("conflict" if observed == {True, False} else
                             "blocked" if False in observed else
                             "ready" if True in observed else "unknown")
    return result


@dataclass(frozen=True)
class Flow:
    cutoff: int
    usable: int | None
    ordinary_due: int | None
    contingent_due: int | None
    protected_due: int | None

    def __post_init__(self):
        _nat(self.cutoff)
        for amount in (self.usable, self.ordinary_due, self.contingent_due,
                       self.protected_due):
            if amount is not None:
                _nat(amount)


@dataclass(frozen=True)
class Scenario:
    name: str
    flows: tuple[Flow, ...]

    def __post_init__(self):
        _name(self.name)
        if type(self.flows) is not tuple or not self.flows:
            raise ValueError("nonempty payment schedule required")
        if any(not isinstance(f, Flow) for f in self.flows):
            raise ValueError("expected payment flows")
        dates = tuple(f.cutoff for f in self.flows)
        if dates != tuple(sorted(set(dates))):
            raise ValueError("payment cutoffs must be strictly increasing")


def cash_schedule(opening, scenario):
    """Joint prefix cash including guarantee calls and protected service.

    Each flow is incremental, disjoint and usable/due in that interval.
    A shortfall is an arithmetic finding, not a legal default. Missing
    data prevents exact subsequent balances without erasing earlier ones.
    """
    if opening is not None:
        _nat(opening)
    balance = opening
    rows = []
    for f in scenario.flows:
        amounts = (f.usable, f.ordinary_due, f.contingent_due, f.protected_due)
        if balance is None or any(v is None for v in amounts):
            balance = None
        else:
            balance += f.usable - f.ordinary_due - f.contingent_due - f.protected_due
        rows.append({"cutoff": f.cutoff, "balance": balance,
                     "status": ("unknown" if balance is None else
                                "shortfall" if balance < 0 else "covered")})
    return rows


@dataclass(frozen=True)
class Concern:
    issue: str  # stable across contract substitution
    epoch: int  # advances when materially reopened
    owner: str
    opened_at: int
    useful_by: int

    def __post_init__(self):
        _name(self.issue)
        _name(self.owner)
        _nat(self.epoch)
        _nat(self.opened_at)
        _nat(self.useful_by)
        if self.useful_by < self.opened_at:
            raise ValueError("deadline precedes concern")


@dataclass(frozen=True)
class Resolution:
    issue: str
    epoch: int
    available_at: int
    independent_verified: bool
    disposition_verified: bool | None

    def __post_init__(self):
        _name(self.issue)
        _nat(self.epoch)
        _nat(self.available_at)
        _flag(self.independent_verified)
        _finding(self.disposition_verified)


def outstanding(concerns, resolutions, now):
    """A new contract or missed deadline cannot close a stable concern."""
    _nat(now)
    _unique([c.issue for c in concerns])
    result = []
    for c in concerns:
        if c.opened_at > now:
            raise ValueError("future concern in current roster")
        findings = {r.disposition_verified for r in resolutions
                    if (r.issue, r.epoch) == (c.issue, c.epoch)
                    and c.opened_at <= r.available_at <= now
                    and r.independent_verified
                    and r.disposition_verified is not None}
        if findings != {True}:
            result.append({"issue": c.issue, "epoch": c.epoch, "owner": c.owner,
                           "useful_by": c.useful_by, "late": now >= c.useful_by,
                           "status": "conflict" if findings == {True, False}
                           else "unresolved"})
    return result


@dataclass(frozen=True)
class Payoff:
    good: int
    bad: int
    good_support: int
    bad_support: int
    fee: int

    def __post_init__(self):
        if type(self.good) is not int or type(self.bad) is not int:
            raise ValueError("signed integer payoffs required")
        for v in (self.good_support, self.bad_support, self.fee):
            _nat(v)

    def base(self):
        return self.good + self.bad

    def transfer(self):
        return self.good_support + self.bad_support - 2 * self.fee


def incentive_reversal(safer, riskier, comparable):
    """Strict reversal under two equally weighted states and risk neutrality."""
    _finding(comparable)
    if comparable is not True:
        return None
    gap = safer.base() - riskier.base()
    wedge = riskier.transfer() - safer.transfer()
    return 0 < gap < wedge


def review(stage, receipts, opening, scenarios, concerns, resolutions,
           *, scenario_roster_complete, concern_roster_complete,
           safer, riskier, comparable, independent_terms_reviewed):
    """Return distinct blockers and a non-authorizing review result.

    Roster completeness and terms review are independently warranted
    inputs. Do not derive them from the number of rows or assertions.
    The caller must separately obtain lawful authority and recheck
    against live records at the actual commitment boundary.
    """
    for flag in (scenario_roster_complete, concern_roster_complete,
                 independent_terms_reviewed):
        _flag(flag)
    for rows, cls in ((receipts, Receipt), (scenarios, Scenario),
                      (concerns, Concern), (resolutions, Resolution)):
        if type(rows) is not tuple or any(not isinstance(r, cls) for r in rows):
            raise ValueError("typed immutable record roster required")
    if not isinstance(stage, Stage) or not all(isinstance(x, Payoff)
                                               for x in (safer, riskier)):
        raise ValueError("stage and two payoff records required")
    if opening is not None:
        _nat(opening)
    _unique([s.name for s in scenarios])
    clocks = {tuple(f.cutoff for f in s.flows) for s in scenarios}
    if len(clocks) > 1 or any(t < stage.now for clock in clocks for t in clock):
        raise ValueError("use the same current/future payment cutoffs")
    conditions = stage_findings(stage, receipts)
    cash = {s.name: cash_schedule(opening, s) for s in scenarios}
    pending = outstanding(concerns, resolutions, stage.now)
    risk = incentive_reversal(safer, riskier, comparable)
    blockers = []
    if not stage.roster_complete:
        blockers.append("prerequisite-roster-incomplete")
    if any(s != "ready" for s in conditions.values()):
        blockers.append("stage-readiness-unestablished")
    if not scenario_roster_complete or not scenarios:
        blockers.append("scenario-roster-incomplete")
    if any(r["status"] == "shortfall" for rows in cash.values() for r in rows):
        blockers.append("joint-funding-shortfall")
    if any(r["status"] == "unknown" for rows in cash.values() for r in rows):
        blockers.append("joint-funding-unresolved")
    if not concern_roster_complete:
        blockers.append("objection-roster-incomplete")
    if pending:
        blockers.append("material-objection-open")
    if risk is None:
        blockers.append("incentive-comparison-unresolved")
    if not independent_terms_reviewed:
        blockers.append("independent-terms-review-unestablished")
    return {"scope": {"workfront": stage.workfront, "revision": stage.revision,
                      "now": stage.now}, "conditions": conditions, "cash": cash,
            "outstanding": pending, "strict_incentive_reversal": risk,
            "blockers": blockers, "review_clear": not blockers, "execution": False}


def exercise():
    """Synthetic matched baseline, adverse exposure, and revised contract."""
    stage = Stage("crossing-A", "v1", 2, ("land", "utility", "agreement"), True)
    receipts = tuple(Receipt(stage.workfront, stage.revision, c, 1, 5, True, True)
                     for c in stage.required)
    regular = Scenario("regular", (Flow(3, 8, 5, 0, 3), Flow(4, 8, 5, 0, 3)))
    stressed = Scenario("call", (Flow(3, 8, 5, 4, 3), Flow(4, 12, 5, 0, 3)))
    funded_call = Scenario("call", (Flow(3, 12, 5, 4, 3), Flow(4, 8, 5, 0, 3)))
    concern = Concern("unsafe-utility", 1, "review-office", 1, 3)
    options = dict(scenario_roster_complete=True, concern_roster_complete=True,
                   safer=Payoff(8, 8, 0, 0, 0), riskier=Payoff(20, -10, 0, 10, 0),
                   comparable=True, independent_terms_reviewed=True)
    return {
        "bounded_baseline": review(stage, receipts, 0, (regular, funded_call), (), (), **options),
        "joint_stress": review(stage, receipts, 0, (regular, stressed), (), (), **options),
        "replacement": review(replace(stage, revision="v2", now=3), receipts, 0,
                              (regular, funded_call), (concern,), (), **options),
    }


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2, sort_keys=True))
