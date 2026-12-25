# Who still needs the key?

A field exercise for [the Commonwealth](../README.md). Read alongside [the independent safeguards](INDEPENDENT_SAFEGUARDS.md). This advisory comparison can narrow an existing grant. It cannot issue one or settle an obligation.

A district provides accessible transport. A dispatcher has standing access to every rider’s address. A new system can release just the next pickup location. Before renewal, have someone outside dispatch check the alternatives with riders and drivers. Record the purpose, resources, operations, duration, last usable time for correction and who covers a missed trip.

1. Exclude unapproved plans. Verify service, timeliness, privacy, safety and transferred costs. A plan requiring a rider to wait outdoors all morning fails that test.
2. For each remaining plan, look for another eligible plan using a strict subset of its rights. If one exists, decline the broader plan. If two rights sets are incomparable, refer the tradeoff to those affected. Passing this filter alone never authorizes dispatch.
3. At expiry or surrender, stop using that grant. Assign outstanding rides, appeals and repairs to a named accountable office. Verify delivery separately. A successor needs independent authorization. Test actual loss of access, including copies and cached credentials.
4. Revisit the comparison whenever the options change. If the inventory is incomplete, escalate to independent review and arrange continuity under separate authority. Do not silently cancel a ride.

## Reproduction

Run `python -m commonwealth.return_key` and `python -m unittest discover -s tests -p 'test_return_key.py'`. The [Lean module](../formal/Commonwealth/ReturnKey.lean) builds through the Commonwealth root. It proves rejection of excess, expiry, surrender, unchanged duties, independence of permission from debt and idempotent return. A two-plan example admits the visit and rejects the standing key.

The Python experiment enumerates two three-bit rights sets, six Boolean flags and three times around expiry. A separate bit-mask oracle checks the set implementation. Across 12,288 cases, 237 passed the filter. Of 64 live pairs with two eligible plans, 19 displaced the broader first plan, 19 favored the narrower first plan, eight tied and 18 were incomparable. Surrender blocked every subsequent attempt under that grant and preserved both duties.

## Where the original comparison can fail

A dishonest office could omit the narrower plan and mark the inventory complete. The model would then allow the larger grant. An office can also label waiting time harmless. Keep the independent inventory and the rider’s objection outside the dispatcher’s control. The model trusts those inputs. It does not enforce revocation in a live system, verify the adequacy judgment or prove that anyone received a ride. The Lean examples and Python oracle test related specifications, without a general proof of equivalence.

## Continuing access requires independent review

Use [necessity.blockers](../commonwealth/necessity.py) for continuing access. Review.permits compares options within one account only. It is insufficient for renewal. An empty blocker list is conditional clearance for comparison, never a credential or extension. Disagreement triggers independent reconciliation. Arrange the ride under separate authority and keep outstanding obligations intact.

* Before receiving the request, obtain the grant, epoch, clock, authority state, duties and ordered inventory from protected intake. Include alternatives found through accessible rider reports and records outside dispatch. Do not take the master record or expected policy pin from the applicant.
* Role 0 independently discovers alternatives. Role 1 tests fitness, including missed trips, waiting time and shifted costs. Both must endorse the exact comparison with separate underlying records. Include beneficiaries of continued access, appointment, funding and dismissal control in the reviewed lineage. Include indirect control and evidence origins in each channel. Use a common identity registry.
* The public-claim protocol binds both journals to the proposed choice and full register. Protect enrollment and the expected pin separately. Even reordering requires reconciliation. Disclose reasons and accept objections outside dispatch. Unresolved or adverse history blocks clearance. Carry unresolved findings forward into each new epoch.
* Recheck whenever conditions change. If both reviewers collude or the protected inventory is false, a false pass remains possible. A digest establishes correspondence to the enrolled record, never its truth. Synthetic fixtures manufacture evidence solely for testing.

Run `python -m commonwealth.necessity_experiment` and `python -m unittest discover -s tests -p 'test_necessity.py'`. The 648 cases cross two fitness states, two choices, three reports, nine control configurations, three verdict histories and two epochs. Six pass, including three genuine needs for broader access. The original comparison admitted excessive access in 54 concealments and 54 false inadequacy reports. The independent check rejects all 108. Further tests isolate missing sources, copied origins, control overlap, objections, stale authority and surrender.

Lean Continue adds independence, current evidence, resolved objections and exact agreement to the original bounds. It proves conditional exclusions and admits a legitimate visit. It abstracts journal authentication, evidence freshness and real-world discovery. A general equivalence proof with Python remains open.
