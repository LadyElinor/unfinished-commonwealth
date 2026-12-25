"""Continuing-access review. The protected register, scope, time and pin
must come from the independent intake, never from the applicant."""
from dataclasses import dataclass
from .independent_safeguards import Journal, Policy, Target, digest, review
from .return_key import Option, Review


@dataclass(frozen=True)
class Register:
    grant: int
    epoch: int
    baseline: Review  # protected master record, including clock and surrender

    def target(self, choice: Option) -> Target:
        def wire(o):
            return [sorted(o.rights), o.adequate, o.authorized]
        b = self.baseline
        payload = ['continuing-necessity/v1', b.now, b.expiry, b.surrendered,
                   b.complete, sorted(b.outstanding), wire(choice),
                   [wire(o) for o in b.options]]
        return Target('public_claim', (self.grant, self.epoch), digest(payload))


def blockers(register: Register, submission: Review, choice: Option,
             policy: Policy, journals: tuple[Journal, ...], expected_pin: str):
    """An empty tuple passes this comparison only. No grant is created."""
    b = register.baseline
    if submission != b:
        return ('disputed_inventory_or_findings',)
    if not b.permits(choice):
        return ('outside_original_bounds',)
    if any(c.source in policy.reviewed_lineage for c in policy.channels):
        return ("holder_as_source",)
    return review(register.target(choice), b.now, policy, journals, expected_pin)
