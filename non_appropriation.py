"""Advisory screen for a single proposed intervention and a separate duty."""
from dataclasses import dataclass, fields


@dataclass(frozen=True)
class Case:
    dependent: bool
    grateful: bool
    mandate: bool
    consent: bool
    urgent: bool
    necessary: bool
    reviewed: bool
    scoped: bool
    live: bool
    conscience_free: bool
    safe_exit: bool
    duty: bool
    delivered: bool

    def __post_init__(self):
        if any(type(getattr(self, f.name)) is not bool for f in fields(self)):
            raise TypeError("use explicit booleans")


def assess(c: Case) -> tuple[bool, bool]:
    eligible = (c.mandate and c.scoped and c.live and c.conscience_free
                and c.safe_exit and (c.consent or
                (c.urgent and c.necessary and c.reviewed)))
    return eligible, c.duty and not c.delivered
