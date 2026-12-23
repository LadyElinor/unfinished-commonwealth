"""Strengthened formation review. Legacy functions remain explicit projections."""
from dataclasses import fields
from . import formation
from .independent_safeguards import Target, CostPlan, Delivery, digest_ok, review

def formation_target(p, kind, payload):
    # Include all structural proposal data relevant to eligibility, excluding
    # the changing evaluation tick and attestations. Payload identifies exact
    # external consent/authority, public proposition, or cost/roster record.
    if type(p) is not formation.Proposal or kind not in (
            "coercion", "capture", "public_claim", "dependent_cost") or not digest_ok(payload):
        raise ValueError("invalid formation target")
    key = tuple(getattr(p.scope, f.name) for f in fields(p.scope))
    reliance = 2 if p.public_reliance is None else int(p.public_reliance)
    return Target(kind, (*key, int(p.kind == "sacrifice"), p.resource_owner, reliance), payload)

def duty_target(duty, payload):
    if type(duty) is not formation.Duty:
        raise ValueError("invalid duty")
    return Target("fulfillment", duty.key, payload)

def _review(target, now, evidence, anchors):
    item = evidence.get(target.kind)
    if item is None:
        return ("missing_protected_intake",)
    policy, journals = item
    return review(target, now, policy, journals, anchors.get(target.kind))

def blockers(p, consent, mandate, safeguards, claim, *, payloads, evidence, anchors, cost_plan=None):
    base = list(formation.blockers(p, consent, mandate, safeguards, claim))
    kinds = ["coercion", "capture"]
    if p.public_reliance is True:
        kinds.append("public_claim")
    if p.kind == "sacrifice":
        kinds.append("dependent_cost")
        if type(cost_plan) is not CostPlan or not cost_plan.complete():
            base.append("dependent_cost:unreconciled_roster_or_cost")
        elif payloads.get("dependent_cost") != cost_plan.payload():
            base.append("dependent_cost:cost_payload_mismatch")
    for kind in kinds:
        if not digest_ok(payloads.get(kind)):
            base.append(kind + ":missing_exact_payload")
            continue
        for reason in _review(formation_target(p, kind, payloads[kind]), p.now, evidence, anchors):
            base.append(kind + ":" + reason)
    return tuple(base)

def eligible(*args, **kwargs):
    return not blockers(*args, **kwargs)

def duty_status(duty, receipt, *, now, delivery, evidence, anchors):
    old = formation.duty_status(duty, receipt)
    if old != "settled":
        return old
    if type(delivery) is not Delivery or not delivery.complete():
        return "open"
    return "open" if _review(duty_target(duty, delivery.payload()), now, evidence, anchors) else "settled"
