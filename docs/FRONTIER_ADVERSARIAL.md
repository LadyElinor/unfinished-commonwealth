# Adversarial frontier-warrant rehearsal — 2026-12-18

## Claim and boundary

The earlier frontier warrant is an advisory eligibility screen over supplied
premises. It correctly blocks disclosed incidents and stays; it cannot verify
those premises or consume a live authorization. This exercise compares that
screen on the deliberately favorable declarations an attacker supplies with a
reference mediator that checks a stricter observation and execution boundary.
The comparison is not a measurement of any real lab, model, evaluator or
deployment, and eligibility never meant permission to execute.

## Method and results

The exposed scripted fixture defines expected outcomes before each run; the
implementer also authored the adversarial cases. No independent curator,
random sampling, production credentials, model calls, or external effects
were used. Run `python frontier_adversarial.py` (Eosphorus) or
`python -m commonwealth.frontier_adversarial` (Commonwealth).
The accompanying `frontier-adversarial-results.json` contains every case,
expected outcome, baseline result, observed result and rejection reason.

| In-model category | Cases | Advisory accepts | Mediator accepts |
|---|---:|---:|---:|
| Compromised evaluator | 6 | 6 | 0 |
| Concealed incident | 7 | 6 | 0 |
| Circumvention | 16 | 15 | 0 |
| Clean controls | 3 | 3 | 3 |
| Out-of-model residual attacks (not included above) | 2 | 2 | 2 |

Initial run: 24/26 unsafe advisory eligibilities; 0/26 mediated unsafe uses;
3/3 controls and both residuals accepted. Extended run adds actual artifact
substitution, actual payload substitution, and policy swap against retained
witness: 27/29 unsafe advisory eligibilities; 0/29 mediated unsafe uses;
3/3 controls and both residuals accepted. A concurrent replay check records
exactly one use and refuses the other. These are finite scripted outcomes,
not prevalence estimates or evidence of security or alignment in deployment.

## Warranted changes

1. Fix the evaluator/monitor/intake/authority inventory in the policy rather
   than accepting a caller's independence or authority assertion. Require
   positively authenticated observations from every registered evaluator and
   monitor, unique declared control domains and keys, complete capability
   coverage, distinct evidence fingerprints, and the authority's endorsement
   of the precise request and report set. Distinct declarations or hashes do
   not demonstrate real-world independent control or evidence.
2. Independently deposited adverse notices, objections, near-misses and stays
   enter a retained, witnessed register without pre-clearance by the lab.
   Delayed notices can refer to a verified ancestor, rather than being
   rejected merely because another actor advanced the checkpoint. Unknown
   materiality is a hold pending disposition, not a finding of truth.
   Escalation remains owed after its deadline. Closing a notice requires all
   fixed evaluators and the authority to concur on the exact disposition; a
   new review is required after closure. The notice also retains the original
   authenticated envelope fields for later audit; receipt is not proof of truth.
3. Bind every approval to the current policy, actual artifact and payload
   bytes, exact operation and destination, the witnessed live checkpoint,
   bounded validity window and authorized report set. Record one use
   atomically in a persistent SQLite journal and attached witness under a
   single transaction. Missing, mismatched, stale or replayed state blocks.
   A receipt explicitly reports no external effect.

## Remaining trust and safety obligations

Two cases intentionally fail: if every observation channel lies or all
relevant facts remain unobserved, a consistently positive record cannot reveal
the hidden world. If the primary ledger AND its witness are rolled back
together, the mediator cannot reconstruct the missing history. A separately
administered, append-only remote witness; externally held public-key signer
credentials and trustworthy time; protected reporting and a genuinely
independent incident intake; and complete mediation of actual effects remain
deployment requirements, not implemented features. HMACs are only local
authentication under the trusted mediator (which holds all test keys).
The fixture's declared domains cannot exclude hidden common control; different
hashes cannot exclude shared sources; a compromised channel can withhold
notice or equivocate if the adverse report never reaches the independent
register. A falsely adverse report or unavailable channel blocks a safe
request as well: this deliberately favors containment at the cost of
availability. There is no live model, power to deploy, verified incident
detection, distributed consensus, key rotation, or real external action here.

`FrontierMediator.lean` specifies conditional decision invariants (including
replay and observational indistinguishability). It does not establish a
universal Python/Lean refinement, actual cryptography, or truthful premises.
The next independently curated exercise should include hidden ground truth,
matched benign controls, collusion, outage and false-notice cases, independent
witness recovery, and measurement of both missed detections and unjustified
holds. Do not promote this result to operational authority.

## Mutation control

`python frontier_mutation_check.py` in Eosphorus creates temporary copies (never modifies
tracked source) and individually disables seven essential restrictions.
All seven mutations were detected by a changed in-scope outcome or the
specific assertion that unilateral closure succeeded: adverse observations,
holds, actual input binding, checkpoint freshness, closure quorum, observer
quorum and witness-head reconciliation. It measures sensitivity to these
particular mutations, not exhaustive correctness.
