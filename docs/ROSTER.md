# The person outside the register

A transport office counts accepted bookings. A hospital porter records requests, including refusals. A resident with a refusal slip deserves a hearing even when the booking system cannot find her. The slip alone cannot establish deception, entitlement to a seat or the cost of a missed journey.

## Reproduce the experiment

Run `python roster_experiment.py` and `python -m unittest discover -s tests -p test_roster.py` from the root. The evaluator knows four fictional requests. The checker first sees only the office and witness lists. The evaluator enumerates all 16 subsets for each source, then reruns each pair supplying the complete census as a positive control.

| Observation | Pairs out of 256 |
|---|---:|
| Witness supplied at least one absent ID | 175 |
| At least one ID still invisible to both | 175 |
| New ID discovered and another still missing | 110 |
| No additional ID despite invisible cases | 65 |
| Lists identical and incomplete | 15 |
| Invisible after supplying the complete census | 0 |

Rows overlap. These counts describe the constructed input space, not probabilities for real institutions. The complete census succeeds by construction. In the 110 mixed cases, the discovery of one omission could easily have ended the inquiry too early.

## Use and limits

[Reconciliation](../commonwealth/roster.py) takes a common scope, source snapshot IDs, controllers and stable pseudonymous case IDs. Supply previous snapshots through baseline and retain the original findings and repair evidence separately. A prior snapshot flags removal. Reusing a snapshot ID with different contents is rejected. A new snapshot requires a new ID. Repeated copies do not add people. Origins are provenance labels, not votes.

Review discrepancies with affected people through a protected channel. Check scope, eligibility, identity matches and duplicates before treating candidates as confirmed members. Provide a way to challenge mistaken inclusion. Keep personal details out of public experiments. Within the checker, identifiers are assumed correctly matched and in scope. Verify those assumptions externally before using the bounds.

The [truthfulness audit](TRUTHFULNESS.md) runs over the union. A null population upper bound means that the available evidence provides no defensible ceiling. An externally attested frame must match the union, have a distinct controller and origin, and cover the relevant period. Disagreement reopens the inquiry. Matching labels and lists cannot prove independence or completeness. A false attestation can still fool the checker. Unknown harm remains unknown. The review creates no execution authority.

[Lean](../formal/Commonwealth/Roster.lean) proves that when external evidence covers every genuine omission and the union is reviewed, every genuine case is reviewed. The external coverage premise is substantive. Neither the proofs nor the code can identify a person absent from all sources.
