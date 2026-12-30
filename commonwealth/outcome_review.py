"""Review a single durable_delivery obligation. No authority to dispatch or retry."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Review:
    key: int
    revision: int
    traceable: bool
    independent: bool
    standing: bool
    received: bool
    disputed: bool
    harm_open: bool
    reported: bool


def pending(phase: str, key: int, revision: int, review: Review | None) -> bool:
    """Supply authoritative key and current evidence revision separately.
    Unknown facts cannot justify closing. Reported success has no vote.
    """
    if type(review) is not Review or type(phase) is not str:
        return True
    if any(type(n) is not int or n < 0
           for n in (key, revision, review.key, review.revision)):
        return True
    return not (
        phase in ("delivered", "repaired")
        and (review.key, review.revision) == (key, revision)
        and review.traceable is True and review.independent is True
        and review.standing is True and review.received is True
        and review.disputed is False and review.harm_open is False
    )
