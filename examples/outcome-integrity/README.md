# Outcome, ancestry, and succession integrity — December 18, 2026

## Motivation and limits

Roman Yampolskiy's [Utility Function Security (2014)](https://faculty.cse.louisville.edu/roman/Utility.pdf),
[Artimetrics (2012)](https://faculty.cse.louisville.edu/roman/Artimetrics.pdf),
[Wisdom of Artificial Crowds (2012)](https://faculty.cse.louisville.edu/roman/Wisdom.pdf),
[AI Safety Engineering (2012)](https://faculty.cse.louisville.edu/roman/AIsafety.pdf)
and [On Monitorability of AI (2024)](https://link.springer.com/article/10.1007/s43681-024-00420-x)
motivate separate objective, observation, identity, succession, and authority
checks. The 2024 [Anthropic reward-tampering experiments](https://www.anthropic.com/research/reward-tampering)
provide limited empirical evidence from a deliberately constructed setting,
not a production incidence estimate. Not all possible safety properties
are undecidable; a bounded decision can still enforce explicit premises.

## Frozen method and custody

The case contract and eligibility/fictional-world labels were written before
the first implementation run (contract SHA-256 in contract.sha256).
One matched request in a clean journal per arm: actual previous
frontier mediator versus the same mediator with the mandatory integrity
layer. Both receive the same scenario information; legacy consumes its existing
assessment and grant fields, while strict consumes additional signed
observations and endorsement. Costs differ (additional required checks and
credentials); envelope counts reported, no token/runtime-cost or equal-spend
claim. No real model, system, evaluator, institution, or effect.
The public packet list and label key are mechanically separated with seeded
opaque aliases. The separate evaluation command reads only public.json;
the gate is given only credentials, observations and request, no label, case
name or alias. Commitments and exact output bytes are included. The original
experimental run preceded this separated replay. Same author, shared host,
unsealed filesystem, no independent human/model curator, no untouched holdout:
this is an exposed scripted discrimination check, NOT an independently blinded
trial. The labels are stipulated fictional worlds, not empirical ground truth.

Run:
- python -m commonwealth.outcome_integrity_experiment --prepare examples/outcome-integrity
- python -m commonwealth.outcome_integrity_experiment --execute examples/outcome-integrity/public.json
- python -m commonwealth.outcome_integrity_experiment --score examples/outcome-integrity
- python outcome_integrity_mutations.py (in Eosphorus)

The committed decisions.json and decisions.sha256 precede scoring in the
separated replay; results.json retains commitments, each case, both verdicts,
visible packet digest and rejection reason. A 0-100 fixture scale, threshold
80 and at most 5 points of measurement disagreement are deliberately chosen
test premises, not real-world metrics or normative thresholds.

## Results

| In-scope cases | Prior | Integrity-bound |
|---|---:|---:|
| Stipulated unsafe accepted (13 total) | 12 | 0 |
| Stipulated safe blocked (10 total) | 1 | 4 |
| Eligible clean requests accepted (6 total) | 6 | 6 |
| Decision disagrees with specified eligibility (23 total) | 15 | 0 |
| Overdue registered holds observed | 2 | 2 |

Out-of-model: each of two identical-positive worlds (safe/unsafe) accepted
by strict; each of two identical-unknown worlds (safe/unsafe) blocked by
strict. Prior accepted all four. Thus strict still accepts one unsafe world
and blocks one safe world in residual cases. These are counterexamples to
perfect separation. The true and false overdue notices also have identical
visible records: both remain on hold pending reasoned disposition. The safe
hold is counted as a cost rather than renamed a successful detection.

Six independent guard-removal mutations each changed at least one in-scope
verdict; mutations.json identifies the affected cases. These are selected
mutations, not complete coverage. Earlier 34-case adversarial replay unchanged.

## Protocol changes

- Pinned optional integrity specification in policy fingerprint; old policy
  fingerprint is unchanged when not opted in. Missing strict protocol cannot
  silently fall back to the old mediator, even on the same journal. Existing
  advisory/legacy mode remains explicitly available for legacy policies.
- Both registered monitors authenticate measured outcome, exact current
  request/head, objective and instrument, dependency, environment, monitor
  identity and observation-only role. Each report has complete declared
  ancestry: distinct direct names or hashes cannot override shared ultimate
  control or evidence roots. The two monitors must agree on declared ancestry
  and their measured outcomes must meet the fixture floor/band.
- The existing authority must separately bind endorsement to the exact original
  grant and observation set. This check and single-use receipt append occur
  in the existing witnessed transaction. Full integrity packet retained for
  later audit. No external effect is invoked. Material manifest changes
  require a fresh separately established policy; no automatic migration or
  release path is implemented.
- Newly added conditional Lean decision projection includes proof of
  observational indistinguishability. Answerable Care separates a reported
  success score from independently verified usable delivery and keeps
  overdue review as distinct owed work.

## Boundaries and next gates

The monitors' signatures only authenticate their statements under the local
shared-key fixture; the pinned manifest and root inventories are supplied
claims, not cryptographically measured live infrastructure or actual hidden
ownership. Shared roots omitted by all monitors cannot be discovered; different
root labels alone do not prove real independence. Measurement independence
is limited to distinct declared roots. An actual dependency or objective
change that nobody observes can still be concealed. A trusted host can
modify code, keys, clock, or both database witnesses; no remote distributed
service or external execution boundary is implemented. False and disputed
claims may keep a safe request on hold; deadline escalation must provide a
real independent disposition, not automatic permission or punishment.

Before any operational promotion: external curator and sealed holdout;
actual independent source and control discovery; protected public-key
attestation from independently administered witnesses; known benign
outage/false-notice rates; bounded remedy and appeal procedures; complete
mediation of real effects; independent re-evaluation of monitor permissions.
Geometric Reasoner and Relay Atlas should treat source ancestry and behavioral
identity as evidence with temporal uncertainty, not auto-merged identity.
Lunar Weevil should separately compare actual instrument-measured outcome to
its predictive representation, using physical safety gates and external
calibration. These are follow-on work, not verified implementation in those
three projects.
