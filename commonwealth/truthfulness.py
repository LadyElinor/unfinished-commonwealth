"""Offline review of one fixed population. Inputs are adjudicated externally."""
from dataclasses import dataclass

UNKNOWN = "unknown"
YES = "established"
NO = "excluded"
CONFLICT = "conflict"


@dataclass(frozen=True)
class Finding:
    case: str
    representation: str = UNKNOWN
    custody: str = UNKNOWN
    speaker_knowledge: str = UNKNOWN
    intent: str = UNKNOWN
    materiality: str = UNKNOWN
    suppression: str = UNKNOWN
    retaliation: str = UNKNOWN
    duration: int | None = None
    harm: int | None = None
    repair: int = 0
    corrected: bool = False
    disclosed: bool = False

    def __post_init__(self):
        for value in (self.representation, self.custody, self.speaker_knowledge,
                      self.intent, self.materiality, self.suppression, self.retaliation):
            if value not in (YES, NO, UNKNOWN, CONFLICT):
                raise ValueError("invalid finding")
        for value in (self.duration, self.harm, self.repair):
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError("expected natural units")
        if type(self.repair) is not int or self.repair > (self.harm or 0):
            raise ValueError("repair requires documented loss")
        if type(self.corrected) is not bool or type(self.disclosed) is not bool:
            raise ValueError("invalid event")

    def status(self):
        fields = (self.representation, self.speaker_knowledge, self.intent)
        if CONFLICT in fields:
            return CONFLICT
        if NO in fields:
            return NO
        return YES if all(x == YES for x in fields) else UNKNOWN

    def owed(self):
        return None if self.harm is None else self.harm - self.repair


def audit(roster, findings, *, coverage=False, safe=False, independent=False):
    ids = tuple(roster)
    if not ids or any(type(i) is not str or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("require unique fixed case IDs")
    seen = {}
    for row in findings:
        if row.case not in ids or row.case in seen:
            raise ValueError("unknown or repeated decision")
        seen[row.case] = row
    rows = [seen.get(i, Finding(i)) for i in ids]
    states = [r.status() for r in rows]
    protected = (coverage is True and safe is True and independent is True
                 and all(r.retaliation == NO and r.suppression == NO for r in rows))
    return dict(disclosures=sum(r.disclosed for r in rows),
                possible_deception=[states.count(YES), len(ids)-states.count(NO)],
                reporting_conditions_verified=protected,
                decisions={r.case: dict(status=r.status(), owed=r.owed(),
                                        corrected=r.corrected) for r in rows})
