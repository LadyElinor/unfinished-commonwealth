# Epistemic non-appropriation: when may an institution rely on a judgment?

The [earlier desire safeguard](DESIRES.md) protects current, revocable assent, independent examination, real alternatives and safe refusal. The [agency exercise](AGENCY.md) tests whether help can travel. This companion addresses a different problem: an institution may cite an information-integrity judgment as grounds for assent or continued authority after influencing the information environment.

The [Eosphorus case study](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/engineered-consent-evidence.md) records USAID guidance, platform referral proposals, a differentiated protective action and a later legal restraint. None proves enduring changed political preferences or misconduct across the agency. The gate applies equally to our own communications.

## Separate reviews

Before relying on a specific institutional claim, record:

- prior scope and authority for the claim (not a new commission);
- material funding, provenance and underlying source groups, including omissions and challenges to reviewer independence;
- independent review of the particular classification, with independently examinable evidence;
- equivalent standards under sponsor reversal, matching evidence, policy, urgency and risk;
- independently labeled true and false items (including accurate but unfavorable claims) to distinguish discernment from indiscriminate distrust;
- usable correction and appeal with a deadline before the consequential decision, safe intake outside the interested institution, and evidence that the repair reached recipients;
- no outstanding material contradiction. Unresolved or absent evidence means no reliance, not falsity.

Compare transparent, voluntary education and narrow, timely protection from credible threats against less restrictive alternatives. Keep existing services, refusals and remedies protected even if an audit fails. This advisory gate does not forbid separately warranted protective measures; compare and revisit their scope independently. Never force a person to undergo an experiment, describe their desires as inauthentic, or switch providers.

A current protected affirmative agreement is required separately if assent is relevant; verified continuing necessity is required separately for renewal. Neither follows from a claim review or from repeated behavior. A positive output is only an additional necessary condition, not sufficient authorization.

## Adversarial controls and verification

Run `python -m commonwealth.epistemic_review` and `python -m unittest discover -s tests -p test_epistemic_review.py`. The 128 claim combinations and 8 reliance combinations include controls for concealed origin, colluding review, sponsor double standards, indiscriminate distrust, blocked correction, unresolved contradictions, refusal and expired necessity. The Lean specification is in [Desires.lean](../formal/Commonwealth/Desires.lean), namespace EpistemicReview. The generator `python -m commonwealth.epistemic_review --lean` prints all 136 case comparisons for a built Lean environment.

The flags are inputs to a synthetic review, not observations made by the checker. A colluding source can claim independence or hide a contrary record. Identical projected records can arise from distinct histories. The model does not identify a person's authentic wishes, prove that the examiner is independent, or establish that a real program is safe. Any affected person must be able to contest the input record itself without loss of aid or standing.
