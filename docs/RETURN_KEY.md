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

## Where the test can fail

A dishonest office could omit the narrower plan and mark the inventory complete. The model would then allow the larger grant. An office can also label waiting time harmless. Keep the independent inventory and the rider’s objection outside the dispatcher’s control. The model trusts those inputs. It does not enforce revocation in a live system, verify the adequacy judgment or prove that anyone received a ride. The Lean examples and Python oracle test related specifications, without a general proof of equivalence.
