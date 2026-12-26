# The economics of obstruction

A two-route diagnostic for [Before the last useful hour](FUTILITY.md). Run `python -m commonwealth.obstruction` and `python -m unittest discover -s tests -p 'test_obstruction.py'`. All scenarios are invented. The figures describe assumptions that can be challenged, never a valuation of a person's right to speak.

## Solve backwards

Compare the available low-burden procedure B with proposal P for the same issue. A single decision maker chooses the procedure. A challenger then pursues or stops. Hold merits and required safety performance constant unless explicitly testing a difference. Use present values and one time horizon. The challenger maximizes expected incremental value with a hard cash limit. Other motives, collective action and risk aversion can change the result.

For each route let p be the probability of correction if pursued, a the probability without pursuit, V the present value of relief, F the fee payable now, R a certain later credit conditional on filing, H requested minutes, w the value of an hour and C other incremental burdens. Express probabilities as fractions here and per thousand in code.

    M = (p − a)V + R − F − wH/60 − C

Pursue if M is positive and F is affordable. A cash shortfall can bind even at positive M. At an affordable tie the outcome is indeterminate. To represent a real filing deposit, include the deposit in F and the present value of its return in R. Itemize learning, travel, compliance and other costs once. Keep safety and unpriced harms separate. Prior sunk costs do not determine a new marginal decision. Replay estimates the whole path from filing, using requested minutes as a proxy, not a bill for hours already spent.

Let q equal p when pursued and a otherwise. With exposure E per successful correction, incremental retained rents D, added administrative cost K and expected sanction S actually borne by the actor, the payoff difference P minus B is

    Δ = D + E(qB − qP) − K − S

Estimate S using detection, enforcement, collection and who ultimately pays. An award charged to an unrelated public fund can leave S at zero for the chooser. Keep exposure distinct from rents. Do not add the same avoided payment twice. For a nonfinancial objective, run a separate sensitivity analysis with explicit weights or leave the result unknown.

An incentive flag requires a feasible, strictly attractive baseline, blocked or strictly unattractive pursuit under P, lower expected gross relief qV, positive Δ, control over the choice and comparable safeguards. Under these assumptions the chooser strictly prefers P and the challenger stops. This is a conditional prediction for this two-choice game. It is no finding about motive, capture or illegality. An unmatched safeguard or an affordable tie returns unknown. False means this narrow mechanism was not established. For missing data, withhold the comparison rather than entering zeros.

## Worked exercise

The baseline offers V = 100, p = 0.8, a = 0, F = 10, C = 5, w = 20 and 30 minutes. Liquid resources are 50. Baseline M = 55. The actor faces E = 100. Unless stated otherwise a change costs the actor 10, with no new rent or sanction.

| Change | Challenger M | Actor Δ | Interpretation |
|---|---:|---:|---|
| Four hours of visits | −15 | +70 | Strict adverse incentive under the stated controls |
| Delay reduces V to 20 | −9 | +70 | Same merits, less useful relief |
| Same four hours, understaffing with no control or exposure | −15 | −10 | Burden remains, incentive test fails |
| Same four hours with unmatched safety benefits | −15 | +70 | Cannot compare yet |
| Four hours, sanction of 70 borne by chooser | −15 | 0 | No strict advantage, access still poor |
| Fee 60 fully credited later | +65 | +70 | Cash 50 blocks filing |
| Identical fee and credit, cash 60 | +65 | −10 | Filing feasible |
| Four hours, automatic recovery at 0.8 | −95 | −10 | Filing adds no relief |
| Automatic recovery plus actor rent of 25 | −95 | +15 | Lower filings and private gain, no loss of expected relief |
| Four hours, rent 25, no exposure | −15 | +15 | A temporary concession could reward preserving the delay |
| Assistance reduces time to one hour | +45 | −10 | Filing again feasible |

The untreated baseline compared with itself has Δ = 0. At 195 minutes the challenger is indifferent. A change from 194 to 196 minutes crosses that threshold. At expected sanctions of 69, 70 and 71 the actor gains 1, ties or loses 1. Reducing burden and removing private gain solve different problems.

## Field protocol

1. Trace actual design authority, renewals and budget incidence. Separate the rule writer, funder, contractor, regulator and beneficiary. Preserve contrary evidence, including officials who objected.
2. Compare routes with matched risks and outcomes. Look for less costly ways to achieve the same safety, privacy and accuracy. Measure delays, repeat requests, expense, hours, defaults, eligible non-applicants and actual correction. Separate withdrawal from resolution.
3. Record changes in filing and delivery after removing a burden, with comparison groups where feasible. Test staffing gaps, demand shocks and genuine fraud prevention. A rise in filings may indicate restored access. Do not identify silent individuals.
4. Recover choices from dated drafts, objections, cost studies and the response after the effect became known. Ask whether those who can change the rule retain the gains. Financial interest alone leaves causation unresolved.
5. Offer assistance in advance, carry evidence across transfers, preserve the disputed option, verify delivery and review repeated harm independently. Keep existing duties active regardless of willingness or ability to pursue.

[Python](../commonwealth/obstruction.py) links replay_comparison to the original case clock and cumulative requested minutes. Supply the residual value of a late remedy separately. The economics screen cannot clear a procedural flag or cancel a debt. [Lean](../formal/Commonwealth/Obstruction.lean) checks the comparison logic using nonnegative cross-products. The runtime comparison checks 648 combinations of three Boolean assumptions and four boundary values varied across three levels each. The Python tests separately cover the payoff arithmetic, replay and cash constraint. There is no full formal equivalence proof of the empirical inputs or the entire Python pipeline.

[Research notes and primary references](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/obstruction-evidence.md)

[Who keeps the difference?](INCIDENCE.md) follows principal and rewards separately.
