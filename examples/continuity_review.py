"""One fictional ride, one proposed successor. No execution or grant of authority."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Ride:
    # All supplied facts concern this rider and this trip. None means unknown.
    accepted: int | None = None
    fresh_grant: int | None = None
    staffed: int | None = None
    ready_lost: int | None = None
    notice_received: int | None = None
    ride_confirmed: int | None = None
    paid: int | None = None


def review(case: Ride, now: int) -> dict:
    """Single snapshot. The successor needs two ticks, the backup four."""
    def seen(t):
        return t is not None and t <= now

    if any(type(t) is not int or t < 0 for t in [now, *vars(case).values()]
           if t is not None) or now is None:
        raise ValueError("expected nonnegative integer ticks")
    proof = (case.accepted, case.fresh_grant, case.staffed)
    failure = case.ready_lost
    delivered = seen(case.ride_confirmed)
    transferred = False
    if all(seen(t) for t in proof):
        at = max(proof)
        transferred = (at + 2 <= 10 and (failure is None or at < failure)
                       and (not delivered or at < case.ride_confirmed))
    viable = transferred and not seen(failure) and now + 2 <= 10
    fallback = "monitor"
    if delivered:
        fallback = "check remaining loss"
    elif not viable and (now >= 6 or seen(failure)):
        fallback = "review backup now" if now <= 6 else "escalate missed window"
    return dict(
        follow_up="regional" if transferred else "local",
        next_review=fallback,
        receipt="unknown" if not delivered else
                "late" if case.ride_confirmed > 10 else "on time",
        correction_due=seen(failure) and not (
            seen(case.notice_received) and case.notice_received >= failure),
        repair="review outstanding loss" if now > 10 and (
            not delivered or case.ride_confirmed > 10) else "unassessed",
        authority="NONE",
    )


if __name__ == "__main__":
    promised = Ride(paid=3)
    accepted = replace(promised, accepted=4, fresh_grant=5, staffed=5)
    delayed = replace(accepted, ready_lost=6, notice_received=7, ride_confirmed=12)
    for name, case, tick in [
        ("Payment only", promised, 6), ("Accepted", accepted, 6),
        ("Vehicle withdrawn", delayed, 6), ("Late arrival", delayed, 12),
    ]:
        print(name, review(case, tick))
