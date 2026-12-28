# Can the service afford to succeed?

Before renewing a contract, run the same population through two feasible futures. In the second, more people reach suitable, voluntary, durable housing. Include new arrivals and backfill in billable days, remaining support and transition costs in expenses. Hold the horizon, risk mix and external conditions fixed. Ask each affected group to challenge the comparison.

## Three different questions

* With receipts r, costs c and improved receipts s, costs d, pressure exists when s + c < r + d. A cliff occurs if the first margin covers costs and the second cannot. A provider already in deficit may have neither a cliff nor sufficient resources.
* Establish separately whether the actor controls admissions, verification, discharge or prevention. Obtain actual referral terms, related-party control, invoices, cleared payments and independent evidence of delivery. A provider facing a loss might be working exceptionally well. A profitable improvement can still conceal diversion.
* Would we choose this contract? A pass screens out one incentive under the inputs. It grants no entitlement to renewal, continued powers, guaranteed occupancy or compensation. Compare prevention, substitution, public provision and orderly closure, including household costs. Repeat [the incidence test](INCIDENCE.md) before crediting savings.

## Decision protocol

1. Fix the eligible population outside the payee’s register, including rejected and hard-to-place households. Retain unique protected records. Verify housing at agreed intervals, safety, tenancy, returns to homelessness and people lost to follow-up. Cross-check with consenting residents through a protected channel outside the referral chain. Challenge exclusions and reassess adverse selection. No forced contact or penalty for silence. Missing outcomes leave the comparison open.
2. Separate referral, payment, service verification and review. Trace common control, side payments and beneficial ownership. Confirm board members and vendors directly, reconcile site capacity, meals, invoices and receipts. Keep a protected route to contest the examiner. If records conflict, preserve evidence and pause disputed rewards. Arrange uninterrupted shelter, food and support through a safe payer or alternate provider. Investigate with opportunity to answer.
3. Pay separately for justified standby capacity and verified support. Test reduced demand, full backfill, loss of grants and high fixed costs. For a 100-day contract paying one unit per day, costs of 90 leave 10. At 70 days and costs of 80, ten extra units buy solvency, twenty restore the old margin. With costs of 60 no bridge is needed. A floor of 100 also removes the immediate loss but could entrench excess capacity. Reassess at expiry and after every volume change.
4. Prefer a funded transfer of duties or redeployment to prevention where warranted. Name the successor, confirm acceptance and verify continued coverage. Review any temporary bridge independently with a cap, end date and public reconciliation. Never require people to remain in crisis to preserve a service. A failing screen calls for redesign or scrutiny, never automatic withdrawal of care.

## Reproduction and limits

Run `python -m commonwealth.dependence` for eleven cases and `python -m unittest discover -s tests -p test_dependence.py`. [Python](../commonwealth/dependence.py) calculates receipts as rate times the greater of paid minimum and occupied days, plus support. Use one control group and consistent whole units. The minimum bridge is max(0, d−s, r+d−s−c), holding costs fixed. Test later periods separately. It measures exposure, including foregone margin, without deciding what anyone deserves.

[Lean](../formal/Commonwealth/Dependence.lean) proves the threshold in both directions and the cliff implication. CI compares all 16 flag sets and 81 combinations of four amounts from 0 through 2. Unmatched false flags are suppressed in Python as unknown. With contested inputs the margins remain hypothetical. Only the final pass uses every assurance. Counts, contract parsing, identities, evidence and independence require external checks. Equal counts cannot detect a substituted person. The screen neither authenticates evidence nor changes dispatch. See [the research record](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/dependence-evidence.md).

[Can the person change hands without losing help?](AGENCY.md) examines provider-specific barriers.

[Inclusive advance](INCLUSION.md) tests whether a claim of broad improvement retains the original population and protects necessary support and reliable service.
