# Inclusive advance: keep the right, deliver the service, widen the opportunity

## Governing obligations

1. Equal standing and protected rights cannot be traded for economic output.
2. Distinguish installed capacity, connection or entitlement from verified, affordable, reliable delivery.
3. Fix the eligible population and priority cohorts outside the beneficiary institution's register. Predeclare meaningful outcome, comparison period, and minimum count of people whose opportunity must improve in each cohort. Keep privacy, refusal and standing to contest.
4. Do not use representation, aggregate income, spending or grants as a substitute for a verified change in the distribution of opportunity. Record lower-income groups, geography, disability and other relevant intersections; do not infer a population-wide total by summing overlapping cohorts.
5. Sustain essential support regardless of progress or evaluator disposition. Do not require independence where it is neither possible nor desired. No forced exit or contact. Maintain service while a payment or achievement claim is contested.
6. Assign named stewards, maintenance funds and a continuity plan. Keep an independent route for objection and repair. Inspect the person at the far end of the service chain, not only the office's receipt.

## Operational test

A **claim** of inclusive advance may pass this necessary-condition screen only when all eight assurances hold: frozen scope, matched identities, independent verification, comparable horizon/outcome, equal rights, reliable delivery, continued support, and answerability. For each preregistered priority cohort, the original population is nonempty, every original person is observed, the minimum improved count is positive, and the count meeting the declared improvement threshold is at least the minimum and no greater than the population. A cohort can overlap another but a person's outcome is recorded once by stable pseudonymous ID.

Use the meaningful-outcome indicator appropriate to the intervention, e.g. obtaining a chosen feasible paid-work opportunity, or retaining safe affordable access to a desired service. Preregister the baseline and after measures, minimum individual change (encoded in the score), time horizon, thresholds, comparator, missingness rules, and harm floors. The illustrative threshold 6 of 10 is **not** a universal requirement. A program meeting the count can still harm people; screen rights, service reliability and support across every affected person, not just improvers, and retain objections. Use independent evidence, including voluntary reporting and direct verification where possible; unknown or contested assurance must not become true. A lower-threshold claim may be reported as narrow rather than called inclusive; do not alter the threshold after results. Refusal of follow-up makes the comparison incomplete, never a reason to penalize the resident.

The Python wrapper checks identity-set equality and cohort coverage; duplicate source rows must be rejected before mapping; neither code layer authenticates the registry or facts, audits control ancestry, verifies actual budget/delivery, or detects a false attestation. Those are operating duties. A pass asserts only the stated claims under warranted inputs. A fail asks for review, not automatic renewal denial, closure, eviction, benefit withdrawal or a finding of intent. Narrow improvement and poverty relief remain valuable even when inclusive advance is not established. Integrate this with the existing [dependence](DEPENDENCE.md), [incidence](INCIDENCE.md) and agency screens, not as a replacement for dispatch or a new mandate.

## Reproduce

`python -m unittest discover -s tests -p test_inclusion.py -v`

`cd formal && lake build && python ../commonwealth/inclusion.py --lean Commonwealth.Inclusion > .lake/InclusionComparison.lean && lake env lean -DwarningAsError=true .lake/InclusionComparison.lean`

The bounded examples include top-only gains, answerability and rights vetoes, installed-but-unreliable service, forced exit, missing cohort and same-count identity substitution, threshold boundaries and overlap. 18 test methods exercise the reference wrapper and 849 finite Boolean/count vectors; CI checks the Python-generated projection against Lean (not the wrapper's real-world evidence assumptions). No claim of clinical, financial or national efficacy follows. See the [South Africa evidence](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/inclusion-evidence.md).
