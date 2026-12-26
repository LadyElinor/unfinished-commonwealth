# Can the person change hands without losing help?

[Financial dependence](DEPENDENCE.md) asks whether success costs an institution money. This exercise reverses the direction. Hold the person’s need constant. Can they replace the institution and keep what they need? A willing decision to stay can coexist with a real freedom to go.

## A rehearsal before any transfer

1. With the person and an advocate of their choosing, list each indispensable function, including accessibility, timing, ongoing affordability and the ability to complain safely. Protect the option of staying. Record the last guaranteed service day, money available before any reimbursement and the point at which a missed service would harm them. Use finer time units for time-critical care.
2. Trace ownership, vetoes and interests through payer, referrer, provider, successor and examiner. Use an independently examinable reviewer. Verify acceptance and capacity with the receiving service. Rehearse a representative task with synthetic or consented, minimized records. Test whether the successor can use them without the old provider’s continuing permission. A file download alone cannot establish this.
3. Compare an actual route with a credible version removing the disputed constraint. Hold needs, safety, resources, underlying scarcity and time horizon constant. A successful comparison and a failed real route warrant a barrier finding only with evidence of incumbent control. Record the failed function and the intervention. Where feasible, retest after removal and check competing explanations. Separate the gain to the controller from the loss of an option. Examine policy history and objections before attributing purpose.
4. Offer a remedy even when attribution is unresolved. Fund the interval, remove discretionary vetoes, restore records and arrange an independent option. Preserve necessary assistance and witness protection. No forced transfer. Obtain a current, specific, revocable request after accessible explanation. Recheck immediately before moving. Confirm actual delivery afterwards, keep a fallback and reopen at the first failure. Review continuing authority separately.

## Reading the results

[Python](../commonwealth/agency.py) evaluates one person and one proposed route per comparison. A failed candidate does not rule out other providers. Repeat across realistic alternatives, including supported self-direction. Do not substitute a population average. If missing evidence prevents testing a route, leave it unassessed. Never convert silence to refusal or consent.

* **usable** describes the declared route. All required functions must work together. Upfront cost must fit available resources. With inclusive service days, support through day 10 and a start on day 13 require two more days. A later reimbursement cannot buy access today.
* **barrier** flags a controlled loss against a matched alternative. None means comparison or review is missing. False may mean shared scarcity. Neither licenses abandonment. Someone may contest a restriction without asking to move.
* **ready** requires the present route itself to work, independent review and a protected request. Missing comparative research cannot veto an otherwise verified choice. Readiness never executes a transfer, cuts off care or supplies legal authority.

Run `python -m commonwealth.agency` for 14 examples and `python -m unittest discover -s tests -p test_agency.py` for regressions. [Lean](../formal/Commonwealth/Agency.lean) checks 32 Boolean cases and 512 route cases against Python in CI. It proves the exact time extension and preservation of access under lower cost and earlier service with the same protections. The identity, assurance and consent checks surrounding the kernel are Python inputs. Neither implementation verifies real control groups, consent, service quality, necessity or motive. A hostile incumbent can lie about any of them. Preserve a route for the affected person to correct the evidence without involving that incumbent.

[Research and counterexamples](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/agency-evidence.md)
