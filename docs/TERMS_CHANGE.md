# Material changes: notice, consent, continuity, portability, contestability, accountability

**Research-only.** A provider changes a retention rule after people have built work on the old one. Authority and evidence remain separate. Refusal must not erase independently owed continuity, and a promise of repair is not a receipt.

The shared Eosphorus amendment proposes a sufficient noncompensatory screen: verified exact-revision prior notice, affirmative informed exact-revision opt-in, a working old-term or independently acceptable route through the migration horizon, successful export/import, protected independent challenge, named owner and deadline, and absence of retaliation. Silence leaves prior authority unchanged; a wholly new offer need not be treated as an amendment. The screen does not itself grant authority. Temporary emergency eligibility is separate, capped from a stable episode start, independently reviewed, proportionate and expired at the boundary. Unverified evidence and unanswered objections keep remedy closure open. The explicit typed input contract assumes trustworthy scope, chronology, episode identity, independent evidence classification and migration estimate.

## Fixed synthetic fixture design

Before evaluating the grid, the proposed prediction was: notice and consent alone protect the mobile participant more than the dependent participant; long enough exit access removes this synthetic disparity. Equal outcomes in the no-exit arm would contradict that prediction for the declared fixtures. Eight Boolean conditions (N advance notice, C explicit choice not to accept new terms, E old-term transition service); each contains two participants. Day 0 is the effective date. N provides 10 days lead; E provides 30 days of working old-term access. The mobile participant needs 2 days to migrate, the dependent one 30; both decline the new terms. No E means old access ends at day 0. C prevents unwanted processing on a refused account, but alone does not provide access to the old service after discontinuation. Without C, continuing through an uncovered interval entails a potential unwanted-processing risk, not a claim that anyone continued. These are assigned conditions, not observational estimates.

The 30-day observation horizon counts lost usable service days (a proxy for lost work, not actual productivity), missed stipulated deadlines on days 1, 7, 14 and 28, delay at synthetic USD 50/day or 300/day, plus separate base migration costs USD 100 or 4,000. Migration beyond the horizon is unresolved even when observed gap is zero. No participant behavior or infrastructure cost estimates are inferred.

## Results

| Notice | Consent | Exit | Mobile lost days / misses | Dependent lost days / misses | Both can leave in time? |
| --- | --- | --- | --- | --- | --- |
| No | No | No | 2 / 1 | 30 / 4 | No |
| No | No | Yes | 0 / 0 | 0 / 0 | Yes |
| No | Yes | No | 2 / 1 | 30 / 4 | No |
| No | Yes | Yes | 0 / 0 | 0 / 0 | Yes |
| Yes | No | No | 0 / 0 | 20 / 3 | No |
| Yes | No | Yes | 0 / 0 | 0 / 0 | Yes |
| Yes | Yes | No | 0 / 0 | 20 / 3 | No |
| Yes | Yes | Yes | 0 / 0 | 0 / 0 | Yes |

Under the fixed assumptions, dependent delay cost is $6,000 in the notice+consent/no-exit arm, plus $4,000 migration cost. The equivalent mobile participant loses zero days but bears $100 migration cost. Exit removes gap cost, not the cost of migration. Consent changes the scope of permissible continuation, not the duration of migration. Different horizons and feasible alternatives can reverse a factual comparison.

Five adverse controls: a 20-day export delay moves completion to day 40 and leaves a 10-day projected uncovered gap beyond the observed horizon; an unportable archive never completes in the model; retaliatory cutoff causes 20 lost days; five-day transition causes 15 lost days; a 20-day transition exactly covers the dependent participant with ten days notice. Full results in [terms-change-results.json](../examples/terms-change-results.json).

## Verify

```sh
python -m commonwealth.terms_change
python -m unittest discover -s tests -p test_terms_change.py -v
lean -DwarningAsError=true formal/Commonwealth/TermsChange.lean
```

The focused tests include 2,187 tri-state combinations (seven evidence dimensions) and stale/short/unknown/scope/expiry/emergency-renewal and unresolved-receipt controls. The eleven Lean theorems and nine witnesses are checked locally with 4.36.0, no sorryAx; the pinned repository compiler remains 4.19.0. The fixture prediction is satisfied *by the stipulated scheduler*, not an empirical causal finding or proof of contractual breach. A future preregistered independent model-backed study must blind source/provider conditions, preserve full executions and independent scoring, and measure actual participant access and harm. No model calls, deployment or real-world authority changes.

Review hardening: the configurable ordinary advance-notice interval must be positive; zero and (in Python) negative values are rejected. Emergency treatment is separate.
