# Did the person get the afternoon?

A relief worker signs in. A caseworker closes the appeal. The family member who was meant to have the afternoon off still has to answer the bell. Which record should we believe? All three can be accurate.

This local, read-only review accompanies [the decision worksheet](../examples/decision-review-worksheet.md#6-review-the-conditions-of-an-ordinary-life). Try the [exposed fictional packet](../examples/outcomes-v1.json) from the checkout root.

```sh
python -m commonwealth.outcomes_v1 examples/outcomes-v1.json
```

The office finished its procedure at minute 90. The visit arrived at 310, ten minutes past the last useful time. The caregiver remained on call for all 240 minutes. Across the review period the desk saved 600 minutes and the caregiver spent an additional 1,200. We have no labor figures or account from the household that withdrew. A corrected rota reached attendance after its last review. Receipt by eligibility remains unconfirmed. A replacement visit still lacks evidence of discharge.

Change the caregiver’s unavailable periods to `[[60, 120], [180, 210]]`. The result is 150 usable minutes, with a longest stretch of 60. A class requiring 90 continuous minutes remains out of reach. Change the office’s interpretation to “satisfied” and rerun. The caregiver’s own words and the time calculation should stay identical.

## How to read one packet

Pass the same JSON object to `commonwealth.outcomes_v1.lived_outcome_review` or use the command above. Use synthetic, nonidentifying cases. The output includes the **entire input**, including testimony. No redaction, authentication or secure storage is provided. Do not publish private records. The packet digest identifies supplied content, without verifying its truth.

- **Scope and timing.** Use version `outcomes-1`, a case reference, a cutoff (`as_of`) and the last useful minute (`deadline`, inclusive). All timestamps use one case clock. Decision, procedure completion, reported delivery and reassessment are independent observations. Use null for unknown times. Missing confirmation after the deadline leaves actual delivery unknown. Even timely delivery cannot establish benefit.
- **Attention.** Include people who withdrew, were refused, provided care or could not enter the process. Group labels come from the reviewer. Keep each account verbatim, separate from interpretation. Null means no account was supplied. Unheard groups are relative to the roster. An omitted group is invisible to the calculation. Check the roster against an independent source and let people challenge its categories.
- **Time.** Use one relief window per person or null when unavailable. Enter blocked or on-call intervals in minutes from the start, including the start and excluding the end. Overlaps count once. An empty list means no recorded interruption in an observed window. Null means interruptions are unknown. Explain separately whether plans were predictable and a substitute actually took over.
- **Work.** Compare each party’s before and after labor minutes over equal observation periods for equivalent service. Include unpaid work and time spent correcting automation. Unknowns stay out of both totals and appear under missing. Do not infer a net social benefit or causation.
- **Capacity.** Code notice, practical access and time separately as supported, barrier or unknown. A missing assessment leaves all three unknown. Before considering a sanction, identify the barrier, offer a workable alternative and obtain independent review of disputed facts. Evidence of capacity cannot establish intent or authorize punishment.
- **Authority.** Record any mandate reference and exclusive expiry, whether a measure is protective, and prediction accuracy separately. Missing mandate, unbounded protection and expired authority are review flags. A supplied mandate is unverified. An already authorized emergency stop need not wait for this review.
- **Correction.** For one correction at a time, identify the original record and list what each record uses. Include affected notices, copies, downstream decisions and recipients. Record when each received this correction and when it was reconsidered. Earlier receipt or reconsideration cannot settle it. All reachable dependents are visited once, including in cycles. Repair may be unknown, owed, delivered or none-due. Steps reported means only that the supplied dates and disposition meet this narrow check. Verify the disposition and ask who still holds an uncorrected copy. Rerun from new evidence without overwriting earlier packets.
- **Obligations.** Give each remaining duty an ID, owner, review deadline and separate discharge evidence reference. Use null when missing. A reference still needs examination. If the duty transfers, carry the original deadline and document acceptance in the worksheet. An empty register establishes nothing about unrecorded harms.

Lists are limited to 128 rows, times to nonnegative integers through one billion and CLI files to 1 MiB. The review makes no changes to the SQLite journal, original workshop protocol, approvals, legal rights, or emergency powers. It sends no notices and issues no orders. No composite score or automatic finding of justice is produced.

## What a field test would have to learn

Before collecting accounts, agree on consent, privacy, access and deletion with participants. Let them decline without consequences. Invite people outside the completed-case list through a separate channel. Ask which activity they hoped to keep, who could answer the bell, and whether they could leave. Compare their account with the visit log, including disagreement and missing responses. Return the interpretation for correction. Name the person who can still arrange relief and a date to check whether it happened. The [regressions](../tests/test_outcomes_v1.py) test bookkeeping on invented inputs. They cannot answer those questions.
