# Freedom to discover — synthetic pilot, 2026-12-29

No human enrollment, live defaults, collection of queries or service changes.
Research design only. Extends [Agency](AGENCY.md) and Eosphorus Book IV's
[engineered-consent evidence](https://github.com/LadyElinor/Eosphorus/blob/main/book/IV/engineered-consent-evidence.md).

## Frozen design, before scoring

Motivation: Allcott et al., [Sources of Market Power in Web Search,
January 28, 2026 revision](https://web.stanford.edu/~gentzkow/research/SearchMarket.pdf).
The study distinguishes active choice, incentivized experience and defaults.
We do not calibrate the synthetic inputs to its results or infer authentic desires.

Randomized offers: A existing service/default; B neutral choice; C voluntary
supported comparison trial; D optional reversible alternative default.
No provider-contingent compensation; D requires separate revocable opt-in.
Refusing or staying has no penalty. Preserve accessibility, privacy, safety,
affordability, indispensable functions and records; verified return path.
Outcomes are separate: actual use, independently stated comparative choice,
voluntary uptake, declines, unviable routes and missing observations.
Primary contrast is C minus B in stated alternative choice at simulated day 90
over all assigned, not just completers. Day 30 is descriptive.

Seed 20261229; 4,000 synthetic participants per world, 1,000 per arm with
500 for each mirrored provider label. Synthetic relative quality uniform
[-0.6, 0.4]; positive favors alternative. Known and inertia worlds know
quality; unfamiliar and access-limited worlds subtract 0.35 until C's optional
trial (uptake 0.65). Default inertia probability 0.75 in inertia world, 0.30
otherwise. Access-limited world has 30% unviable alternate routes, which cannot
be used. D isolates inertia without learning by construction; actual exposure
may teach, so this is not an empirical assumption. Preference is a synthetic
response at both checkpoints, not a latent moral truth. There is no modeled
time trend; day-specific passive usage draws do not establish longitudinal effects.
Parameters are invented, not fitted.

Planted predictions: known and inertia worlds absolute C-B <= 0.07;
unfamiliarity C-B >= 0.15; inertia D usage minus stated preference >= 0.15;
access-limited unviable routes never used; symmetric labels invariant.
These are illustrative design tolerances, not significance tests.
No human holdout; empirical validation remains source-gated.

## Audit

Independent roster, one record per ID; discrepancies and known harms fail,
unknown conditions and missing follow-up remain open. Worst/best-case
intention-to-treat bounds retain assigned participants; use cannot fill in
missing choice. A legitimate decision to stay or decline is retained.
A pass only checks declared inputs and does not establish real independence,
authenticity, intent, or authority to transfer. Never withdraw support.

## Field phase (not begun)

Independent ethics and privacy review; partner, budget, accessible consent,
recruitment and analysis registration before enrollment. Determine sample size
from a justified minimum meaningful effect and attrition allowance. Record
eligible and declined recruitment in aggregate; separately track unviable
routes and accessibility. Randomize after consent, stratified by initial
provider and needs. Trial and default-change permissions remain distinct,
revocable; compensation for time independent of provider or selection.
Use minimized, consented representative tasks rather than private search logs.
Measure function, satisfaction, costs including unpaid time, continuity,
privacy and choice at 30/90 days, and independently reconcile assignment and
outcomes. Stop the intervention (not necessary help) if any protection fails;
provide independent correction, rollback and recourse. No forced transfer.
No field efficacy claim without observed evidence and independent review.

Run: python -m commonwealth.experiential_comparison
Tests: python -m unittest discover -s tests -p test_experiential_comparison.py

## Correction after initial run

The initial model incorrectly encoded an unviable route as a negative stated
preference, and treated a positive preference as a safety violation. Corrected
before second execution: stated preference is independent of viability; the
usage and trial admission gates prohibit an unviable route. Unmet wishes must
remain visible and are not transfer authorization. The access-limited
world's primary contrast may change; other worlds and previously specified
predictions remain unchanged. This is a semantic repair, not validation on
untouched data.
