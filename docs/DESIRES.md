# Whose wish is it?

Five invented disputes about a proposal to extend a choir programme. Read [The Causes of Our Desires](https://github.com/LadyElinor/Eosphorus/blob/main/book/II/12-the-causes-of-our-desires.md). The question is whether the organizer may rely on the evidence offered. A hold leaves existing services, remedies and a person's standing intact.

## The five experiments

| Proposal | Adversarial change | Control that passes |
|---|---|---|
| Renew the recruitment office | It cites continuing need after the independent register records the last vacancy filled. Self-review also fails. | A verified vacancy remains and independent review agrees. |
| Rely on a signed preference | The organizer steers the voter again at tick 5 before a vote at 6. The two-tick protected interval starts again. | Last influence at 3, protected ticks 4 and 5, private affirmative choice at 6, material influence disclosed, usable alternatives and safe refusal. |
| Assign a pupil to a concert | The pupil chose lessons (7). The director substitutes performance (9). | The pupil independently updates the current choice to 9. |
| Extend rehearsals | Hours of discretionary time change from (6, 6) to (4, 12). Total time rises while one person loses two hours without agreement. | The person freely trades the hours with a floor of 3. With a floor of 5 even agreement fails. |
| Expand automated scheduling | The agent can change 11 schedules. Only 10 people could obtain timely protection and repair. | Limit scope to 10 or fund capacity for 11, with individual safeguards and a working remedy. |

## Use and limits

Call `check` in [desires.py](../commonwealth/desires.py) with validated records. A true prior flag represents all existing prerequisites for the exact action, including [independent necessity review](RETURN_KEY.md) for renewal and current affirmative consent for choice. Never source it from the proposer alone. Run each relevant check, including timeShare for **every** affected person, before combining results. Reject missing data or an incomplete roster. allPass tests conjunction of five results. No rule issues authority or substitutes for the existing commission procedure.

Obtain a separately recorded mission outcome, the full history of material steering including retries, and a private chance to reaffirm or change the decision. Use the latest steering event and the required number of whole intervening ticks. An unsteered choice needs no special delay. Two ticks illustrate the convention only. A current choice may differ from an earlier one. Compare independently maintained purpose identifiers. Protect access to lessons if a concert is declined.

Measure time after travel, care and waiting over the same period. The floor is a protected minimum established beforehand. For care, reach and capacity count people within the same response window. Do not infer care quality from headcount. An uncovered individual vetoes expansion even with spare capacity. Scaling responsibility with reach is a limited operational interpretation of the broader principle.

## Reproduce

Run `python -m commonwealth.desires` and `python -m unittest discover -s tests -p 'test_desires.py'`. The five rule tables contain 16, 864, 36, 108 and 72 rows, with 1, 31, 3, 32 and 6 passes respectively. Another 32 combinations check that only five positive decisions pass together. The ordinary formal comparison script checks all 1,128 outputs against [Lean](../formal/Commonwealth/Desires.lean) using generated examples. The grid covers all flags and natural inputs 0 through 2. The named tests use larger values too.

These are decision examples, not measurements of people. Concealed steering, false roster completeness or a colluding registry can still produce an unwarranted pass. A person can supply omitted evidence and ask for a new decision. The model neither detects private motives nor proves that the intake worked. A failed check is a reason to revisit an arrangement, never a finding that the person lacks agency.

[Outside evidence and challenges to reviewer independence](HEARING.md) extend this comparison when the reported history may be incomplete.

[Epistemic non-appropriation](EPISTEMIC_REVIEW.md) separates review of an information claim, protected assent, and continuing necessity.
