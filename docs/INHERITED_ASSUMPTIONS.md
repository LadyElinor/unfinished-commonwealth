# When a decision changes the evidence

A county drops the last connection home. Riders who needed it disappear from the boarding count. A year later, a forecast based on those counts gives the county a reason to close the route.

The count may be exact. **The county helped create the evidence it now cites.** Ask what the count would have looked like if the connection had remained. Nobody observed that alternative. An earlier timetable, a comparable route and accounts from former riders can each help test it. Record changes in shift hours, fares and season before attributing a difference to the connection.

This fictional extension of the [consultation case](CONSULTATIVE_GOVERNANCE.md) applies [Principles X–XII](PREAMBLE_AND_GUIDING_PRINCIPLES.md#x-examine-what-we-inherit). Use [section 10 of the worksheet](../examples/decision-review-worksheet.md#10-test-an-inherited-assumption) when a rule, forecast or proposed closure depends on a measure the institution itself may have changed.

## One question through six functions

| Function | What to do in the evening bus case | What to retain |
| --- | --- | --- |
| Discover | The evidence office dates the timetable change, the counting window and each reuse of the count. Ask a former rider which trip became impossible. | Distinguish completed boardings, attempted trips and journeys people needed. Keep unknowns. |
| Deliberate | Let workers and neighboring riders test the strongest competing account, such as a shift ending earlier. Compare continued service, a restored transfer and closure. | Give each explanation a check that could count against it. Publish who could challenge the choice of comparisons. |
| Authorize | Before releasing the depot lease, ask when a replacement becomes impractical. Compare that date with the next vote and the time needed to mobilize drivers. | The authorized body explains the cost of keeping an option open and the consequence of losing it. A scheduled review after expiry cannot preserve it. |
| Finance | Cost a trial with a paid driver, accessible vehicle, relief staff and a trip home if the connection fails. Include service displaced elsewhere. | A budget officer documents actual availability, competing commitments and who can release funds. An unfunded fallback remains a gap. |
| Deliver | An operator records completed transfers and missed connections. A separate reviewer invites accounts through a channel outside the operator. | Keep predictions, dispatch logs and reported journeys separate. Protect urgent transport immediately under existing powers. |
| Reconsider | Compare results with the stated prediction. Revisit dependent decisions, including reports that reused the count. | Publish what changed, what is still disputed and who owns repair. Check that each affected office received the correction. |

**A decision about waiting.** Suppose the lease option expires on day 30. Arranging a funded extension takes six days. The public vote is on day 35. The latest start under those assumptions is day 24. A hearing on day 28 would precede the vote and still be too late. Seek a decision while the option is open, or identify the person authorized to accept its loss. An extension also has a cost. Show which other service would pay it. Never defer urgent help for this review.

**A test of learning.** Before a voluntary trial, publish the comparison period, the trip that must be possible, the cost ceiling, who can halt the trial and when to act. A stranded passenger triggers the agreed backup and an immediate safety review. If restoring the transfer leaves completed journeys unchanged, check the announced hours, accessibility and other explanations before renewing. Report who was unreachable and who declined. Preserve their freedom to decline.

## Trace the claim, then check the decision

The Relay Atlas question is who recorded, copied, interpreted and relied on the count. Give each version a reference. Connect records only where the dependency can be supported. A shared author, similar text or common funding is a lead to investigate. Fifty endorsements may express fifty preferences even if they cite one observation. A report can also contain both new measurements and copied estimates. Trace the particular claim within it.

The distinction used in *Wisdom in the Information Age* matters here. The count supports a statement about recorded use. Moving from use to need requires evidence about access. Deciding how much to spend requires a public judgment about duties and burdens. Executing the choice requires independent authority and material capacity. Time determines whether a remedy remains possible.

The [Answerable Care intake example](https://github.com/LadyElinor/AcccountableCare/pull/2) tests the same gap in a different setting. Two applicants with zero visits can have different needs. A clinician or assessor can also repeat an old assumption in a new finding. Check what the reviewer actually examined and allow a challenge before relying on it.

### Run a source trace

Use synthetic, nonidentifying inputs only. Run from the repository root.

```sh
python -m commonwealth.source_trace_v1 examples/consultation-v1.json examples/source-trace-v1.json
```

The [source file](../examples/source-trace-v1.json) links two reports to the same counter log. The shift register also uses a roster of unknown origin. Asking for a review of the log flags the log, both reports and the closure brief. The rider’s dispute and missed opportunity remain visible. Change only `revisit` to `["shift-register"]` and the work narrows to the register and the brief. The boarding report remains outside that review.

- Tie the file to the exact [consultation](../examples/consultation-v1.json) with its `packet_digest`. On revision, inspect differences and prepare a new trace. Retain the earlier snapshot under the agreed retention policy.
- Use up to 128 unique records. A derived record lists its immediate parents. Mark a boundary as observation, simulation or unknown and give it no parents. If a simulation uses records in scope, represent the reported result as derived from the input records and a simulation reference. A reported observation anywhere in the chain says nothing about whether it measured the predicted outcome.
- List the records to check under `revisit`. The report follows every declared downstream path, including branches outside the cited issues. It rejects broken references and cycles. Split successive revisions into separate records. An unknown origin is a gap. Different identifiers alone cannot establish independence.
- For each affected record, assign an owner to check the claim, identify recipients and downstream decisions, and seek correction where warranted. Confirm receipt separately. A flagged report may survive examination unchanged. The tool cannot find missing links, prove cause, establish truth, grant powers or send notices.

## What the science contributes

In [the interview](https://www.youtube.com/watch?v=DfiCs2oW0DQ) and [her essay](https://www.noemamag.com/ai-is-life/), Sara Imari Walker invites us to ask what history made a technology possible. [Assembly theory](https://www.nature.com/articles/s41586-023-06600-9) considers the minimum construction steps under specified rules and the abundance of copies. A shortest construction need not describe an object's actual history. [The scope of the inference is contested](https://link.springer.com/article/10.1007/s00239-024-10163-2). Our procedure follows documented dependencies. It assigns no assembly index to a law and draws no conclusion about machine consciousness or political standing. The software called Assembly elsewhere in this repository is a separate project.

A concrete warning comes from [Obermeyer and colleagues](https://pubmed.ncbi.nlm.nih.gov/31649194/). In a health management algorithm they studied, unequal access distorted the relationship between spending and illness. That finding motivates a question for other settings. The bus case and the proposed trial remain hypothetical.
