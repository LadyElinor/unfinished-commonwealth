# An afternoon without a name: provision, choice and meaning

**Proposed advisory review supplement.** Connects the literary chapter in *The Commonplace* with Eosphorus, [What the afternoon meant](https://github.com/LadyElinor/Eosphorus/blob/main/book/II/13-what-the-afternoon-meant.md). It refines the [civic vision](WHAT_THE_COMMONWEALTH_IS_FOR.md), [agency review](AGENCY.md), [desire safeguards](DESIRES.md) and [outcome review](OUTCOMES_V1.md). It changes no workshop runtime, authority, eligibility, property right or legal obligation.

## Keep the three accounts separate

| Account | Minimum review evidence | Boundary |
| --- | --- | --- |
| Provision: was the opportunity actually usable? | Exact promised function; availability at the relevant time; access including transport, accommodation, paid/unpaid labor, waiting and cost; usable fallback and challenge route; delivery and unresolved failures. | A receipt, budget or scheduled hour is not sufficient. Test the affected person's actual constraints without presuming a private purpose. |
| Exercise: is voluntary access established? | Where relevant, current specific affirmative choice or explicit refusal, adequate protected alternatives, freedom to depart or change one's mind, and continuity of independently owed support. Record unknown if evidence is missing. | Participation, silence, repeat attendance and non-use are not proof of choice or consent. |
| Meaning: what did that opportunity mean to the person? | Only voluntary, purpose-limited testimony if appropriate; record whether absent, withheld, disputed or not sought. | Do not infer private meaning from usage or a proxy. A withheld or absent response is not a negative outcome, not acquiescence, and not an automatic claim of success. |

For an assessment commissioned to achieve a particular outcome (for example, a reading lesson), distinguish evidence of that outcome from the person's private sense of purpose. Necessary safety assessment also has a different warrant; state scope, evidence, proportionality, review and expiring authority. This supplement does not prevent independently justified inquiry or protection.

## Review sequence

1. State the actual commitment and its authorized objective before choosing indicators. Document which obligations are independent of voluntary participation, disclosure or endorsement.
2. Ask whether the promised options were jointly feasible for each affected person in the relevant window. Record the service, cost, timing, travel, accessible entry, alternatives, displaced work and who absorbed the burden. Do not classify one person's leisure as waste because another would have used it differently.
3. Compare otherwise eligible people who participate, decline participation, decline an optional survey, or withhold private reasons. Check the actual service and burden in each case; a declaration of neutrality is insufficient. Distinguish unknown access from observed loss.
4. Separate voluntary feedback from required evidence. Explain why a field is needed, who receives it, retention, and what happens if unanswered. Seek minimized access evidence without demanding personal reasons. Do not penalize refusal to supply an optional account. A survey may be invited rather than compulsory.
5. Give the affected person a protected independent means to challenge a wrong account, or decline further contact. Keep independently owed help available and preserve evidence of structural barriers through other appropriate routes.
6. Close an institutional commitment only on relevant delivery evidence (or an independently justified alternate disposition), not on good intentions, a favorable narrative or the absence of complaint. Keep a named owner, deadline, repair evidence and reopening criterion for outstanding service failures. Closure neither certifies the person's happiness nor extinguishes other obligations.

Report each account separately with evidence status, dissent, missing information and limitations; no aggregate meaning score or single pass flag. A positive result is not an authorization to act.

## Matched adversarial design cases

All cases are invented. These are proposed review controls, not outcomes from a new simulation or real-world evidence.

| Case | Hold constant | Variation | Required disposition |
| --- | --- | --- | --- |
| Survey penalty | Eligibility, safety, service and budget | Optional feedback withheld; provider cancels next visit | Flag conditional access and preserve support; no inference about satisfaction. |
| Protected refusal | Same case | The visit continues with equal access and burden | Positive control for no observed survey penalty; do not promote to proof of overall freedom. |
| Empty room | Zero recorded visits | Accessible room freely unused vs locked room | In the former, non-use alone supplies no failure; in the latter, document the barrier and remedy. Unknown rather than assume if access evidence is missing. |
| Delivered visit, retained bell | Same four credited respite hours | In one case substitute covers all duties, in the other caregiver remains on call | Separate credited time from genuine released time; retain the unfulfilled commitment. |
| Same attendance, different meanings | Both people have verified access and attend four meetings | One freely seeks company, the other quiet | Preserve both as admissible; never infer a shared purpose from the observed record. |
| Privacy vs necessary outcome | Same service request and questionnaire refusal | Optional description of personal values vs narrowly necessary, separately warranted safety information | Leave optional inquiry unanswered without penalty. Evaluate necessity, alternative evidence, safeguards and authority independently for the latter. |
| Correction after promising report | Equal published satisfaction scores | An accessible entrance reported blocked by a visitor or not blocked | Reopen the affected access finding when supported; do not treat the favorable score as rebuttal. |

A real pilot must test service continuity and access with independent, protected observations, including people missing from ordinary records. Use optional feedback as feedback, not as a condition for entry. Minimize collection and avoid inventing purpose, identity or intent. Preserve private records only under independently applicable purpose and retention rules.

## Applying the review

Add these fields to the [decision-review worksheet](../examples/decision-review-worksheet.md#provision-exercise-and-meaning). Use the existing evidence, refund, consent, capacity, review and succession mechanisms without changing the conditions under which they confer authority. The proposed review provides no capability or enforcement guarantee.

The commonwealth's success is not that its members all give the same answer to the question of what life is for. It is that they have genuinely more ways to live, including ones we cannot anticipate, and that the provider remains answerable when those promised ways are unavailable.

## Bounded formal and adversarial review

The accompanying Lean module models three-valued evidence (unknown, supported, contradicted), explicit choice, purpose-bound voluntary testimony, matched survey-loss comparison, separately warranted necessary inquiry, and closure of one institutional obligation. Its 18 named propositions include the general record non-identification argument and concrete twins for non-use, attendance and meaning; eleven additional finite Lean examples test positive and negative paths. An independently justified alternate disposition is a stipulated scoped input, not an automatic substitute for delivery. A disputed delivery keeps closure open. Explicit decline is preserved even if safeguards fail; affirmative exercise requires alternatives, safe exit and continuity. Meaning is represented by arbitrary labels for illustrative counterexamples, never a score or a classification of a person.

Eight Python regression tests cover the cases above and exhaustive noncompensation checks. A generator emits 222 finite Python/Lean comparisons: 18 provision, 24 exercise, 16 report, 18 survey-loss, 128 inquiry, and 18 closure cases. These are finite fixtures over explicit inputs; the generic propositions establish their stated model properties, not the truth of inputs or the authenticity of choice. Unknown is neither a favorable nor adverse finding. No rule grants an execution capability, sets a service entitlement or replaces the existing review and protection mechanisms. Both implementations share the same bounded model; independent real-world validation remains open.

Run `python -m unittest discover -s tests -p test_meaning_opportunity.py -v` and `python formal/compare_runtime.py` with Lean 4.19.0. See [MeaningOpportunity.lean](../formal/Commonwealth/MeaningOpportunity.lean) and [the advisory reference](../commonwealth/meaning_opportunity.py). The module is separate from the execution journal and changes no runtime transition.
