# What could the institution have discovered?

Start with a dated copy of the decisions or representations in scope, held independently of the reporting office. Use one identifier per decision. Preserve the original sources, contradictory accounts and reasons for each finding separately. Run [the checker](../commonwealth/truthfulness.py) on an adjudicated snapshot. It cannot authenticate evidence or establish legal liability.

| Question | Record to examine |
|---|---|
| Knowledge | Who received, read and understood the warning before speaking? Separate custody from personal knowledge. |
| Representation | Preserve exact words, audience, context and date. Set representation to established only for demonstrated falsity. |
| Intent | Look for evidence of a purpose to mislead. Record negligence, recklessness and strategic ignorance separately. |
| Materiality | Identify the choice that fuller information could have changed. |
| Harm | Record the affected people and attributable loss in a named unit. Unknown loss stays unknown. |
| Duration | Preserve first warning, subsequent repetitions and cessation with dates. Choose one duration unit per audit. |
| Suppression | Examine access restrictions, destroyed records and legitimate reasons for confidentiality. |
| Retaliation | Compare duties and pay before and after reporting against matched colleagues and alternative explanations. |
| Correction | Check whether the original audience received a usable correction with comparable prominence. |
| Repair | Credit independently verified restoration to the particular loss. Avoid double credit across decisions. |

For each evidentiary field use established, excluded, unknown or conflict. Exclusion requires affirmative evidence. A blank record merits unknown. The narrow target here requires falsity, contemporaneous speaker knowledge and intent to mislead. A conflict in those fields keeps the decision unresolved. Separately examine literally accurate but misleading omissions and institutional failures to route warnings.

The interval runs from confirmed decisions to the roster size less independent exclusions. It describes logical possibilities, without probabilities. Disclosure and correction do not change the interval by themselves. Every missing row stays in scope. Withdrawing evidence can lower the floor, so never use that floor alone as a performance score. An incomplete roster invalidates comparisons beyond it. Keep previous findings in the history when testing withdrawals.

Reporting conditions require independent coverage, safe access and affirmative exclusion of suppression and retaliation throughout the supplied roster. Even perfect reporting conditions cannot certify that every claim is true. The checker does not issue a trust score or authorize action.

Run `python -m unittest discover -s tests -p test_truthfulness.py`. The withdrawal test covers 256 four-decision status assignments and all 16 retention masks for each. [Lean](../formal/Commonwealth/Truthfulness.lean) proves interval inclusion for any fixed roster when neither confirmed findings nor exclusions increase. Its reporting predicate models suppression through the coverage and safety assumptions. The Python checker also tests the individual findings explicitly.
