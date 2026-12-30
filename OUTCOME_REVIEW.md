# After the visit

A driver completes a delayed journey. The appointment has already passed.
Keep the dispatch receipt. Ask separately whether the resident reached the
promised service and who now owes transport to a new appointment.

Use [pending](commonwealth/outcome_review.py) after the durable delivery
transition for one obligation. This workshop check cannot authorize another
dispatch, write the journal or settle a disputed transition.

1. The custodian supplies the obligation key and current evidence revision
   from outside the review. Advance the revision on every material change,
   including credible contrary evidence or a change to the remedy. Never
   reuse an earlier number. Preserve the reason, source and prior finding.
2. A reviewer outside the provider's control checks the whole revision,
   records the source locator and grounds for independence, and offers a
   safe, accessible opportunity to answer before the opportunity expires.
   Silence supplies no receipt. A person may decline to participate.
3. Check receipt of the promised outcome or agreed substitute. A delivery
   phase alone proves neither. Keep disputes, unknown effects and residual
   injuries open. Record the responsible office, next action and deadline.
   Recheck the actual remedy before clearing harm. Withhold a positive
   review if any required judgment remains unknown.

The [Lean model](formal/Commonwealth/OutcomeReview.lean) assumes these
judgments and a trustworthy revision history. Fabricated attestations or
withheld challenges can defeat the process. The Python tests enumerate
4,608 combinations and separately check malformed inputs and late evidence.
Run python -m unittest discover -s tests -p 'test_outcome_review.py'.
