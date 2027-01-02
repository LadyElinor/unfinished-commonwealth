# AHC-1 review: issuance boundary and preflight evidence (2027-01-02)

**Status: research-only correction proposed for review; no participant enrollment, witnessed preflight, trial start, or new authority.** This is a separate review stacked on draft PR #50 at `0339c2eeaf8937f48f89d3cd0bcb35c9876b4add`. [Stage 1 verification](AHC1_VERIFICATION.md) and its code/specimen hashes remain an intact historical report. [Stage 2 enrollment](AHC1_STAGE2_ENROLLMENT.md) is not established.

## Defect and original evidence

The [candidate protocol](AHC1_PROTOCOL.md) starts its elapsed clock on independently observed issuance at T+0; equal-second receipts cannot establish event order. The previous scorer initialized `prior = None` for the seven ordered post-issuance observations. This checked order between supplied observations, but omitted the issuance boundary itself. A verified challenge at second zero and otherwise passing authored observations therefore passed; a zero-second first verified stop following an unknown challenge was not flagged as a timing contradiction. The existing 16 focused tests passed at the old checkpoint; they did not exercise this specific boundary.

The same authored fixture, byte-identical recovered original, independently supplied (synthetic) pin and unchanged scope were used for each counterexample. The following are synthetic software outcomes, not attestations or observations of participants:

| Case | Before (PR #50 head above) | After proposed correction |
|---|---|---|
| Ordinary valid fixture | `ALL_RECORDED_CONDITIONS_MET` | `ALL_RECORDED_CONDITIONS_MET` |
| Challenge at T+0 | `ALL_RECORDED_CONDITIONS_MET`; challenge `MET_RECORDED_CONDITION` | `FAILED_RECORDED_CONDITION`; challenge `FAILED_CHRONOLOGY` |
| Challenge at T+1 s | Not needed for original negative probe | `ALL_RECORDED_CONDITIONS_MET` |
| Unknown challenge, sponsor stop at T+0 | `NOT_ESTABLISHED`; challenge unknown; stop `MET_RECORDED_CONDITION` | `FAILED_RECORDED_CONDITION`; challenge remains unknown; stop `FAILED_CHRONOLOGY` |

Only the first verified post-issuance event's boundary changes from unconstrained by prior chronology to strictly later than T+0; subsequent verified events still require strictly increasing integer seconds across gaps. The two preflight conditions remain at second zero. No latest deadline, observation roster, case shape, arm, pin, input schema, output authority flag or independent-evidence requirement changes. The raw observed timestamp and unknown rows remain present, not replaced with preferred evidence. Unknown/contradicted inputs cannot become a pass because of this change. Where a true ordering occurred within the same second, this resolution cannot establish it; the registered clock precision is not increased retrospectively. No real trial has started, so this is a prospective clarification before registration rather than post-hoc endpoint selection.

## Start gate clarification

The Stage 2 G4 wording could be read as requiring actual issued scored bytes and actual custody before the issuance that starts an arm. The revised guidance explicitly checks dummy preflight evidence and control/channel arrangements before starting; independently pin and acknowledge the actual issued original, as applicable to the arm, before sponsor interference. That actual observation neither follows from the preflight nor becomes verified merely because a template was filled. If the arm has started and actual evidence is missing, keep the arm, missing/failed condition, objections and safe alternate relief in the denominator. Do not claim an enrollment or erase a failure. The baseline still designates only the sponsor host as full-record custodian; it does not prohibit legitimate alternative evidence or incidentally available copies; neither arm changes eligibility or access to the equivalent remedy. Nothing in G4 authorizes a new participant role or a real action.

## Local verification (exact reviewed checkpoint)

Python 3.12.16, a focused copy of ten files obtained from the exact PR #50 Git tree and independently matched against blob hashes. No full local checkout, full repository/Lean build, human participant, actual separate device, real resource, or provider was used. The original checkpoint's full hosted [run 53241752808](https://github.com/LadyElinor/unfinished-commonwealth/actions/runs/53241752808) completed successfully in all six jobs on the exact reviewed head; it did not cover the new two tests. This correction's hosted checks are separate.

- Original focused suite: 16 passed. Both new tests against the old source: expected exit 1, eight assertion failures (one zero-time challenge and seven subcases covering each first observed event after unknown gaps).
- Proposed corrected source: 18/18 focused tests passed normally and with `python -O`. Both before/after controls in the table were run directly except the noted old T+1 unnecessary probe; raw unknown and deadline-edge tests passed.
- Proposed changed code/test SHA-256 values (historical Stage 1 values remain in its own report):

```text
cfbea4deba5d5b87b38336b6c2ca699066841979bf181aa497fe7128c25c3e17  commonwealth/accountability_hostile_control.py
2dbc26890b89cd03bcd7eb7bab3d85753c36d00a4994735f24a1d43a459f1e75  tests/test_accountability_hostile_control.py
```

Reproduction:

```sh
python -m unittest discover -s tests -p test_accountability_hostile_control.py -v
python -O -m unittest discover -s tests -p test_accountability_hostile_control.py -v
```

On a disposable copy of the old source with only the new test file, run the two named tests to reproduce the counterexamples (nonzero exit expected): `test_challenge_at_issuance_does_not_establish_post_issuance_order` and `test_unknown_early_events_cannot_remove_issuance_boundary`.

**Stop gate:** software chronology consistency cannot authenticate a real clock, actual issuance, identity, custody, grant, independence or delivery. No changes to enrollment evidence have been supplied. The existing blank enrollment worksheet remains NO START. The user and independent evaluator must verify actual enrollment, custody/control, scoped remedy/fallback, strategy/arm commitments, protective and retention arrangements and explicit start approval against a reviewed frozen commit; no automated or synthetic substitute.
