# Does the objection reach the next decision?

The council disputes a proposal. A clerk transfers the case. The next office finds the objection in the archive but receives a gate decision that permits action. What must it check before relying on that decision?

This [experiment](../governance_experiment.py) tests the decision rules of TrustedRuntime alongside a [Lean model](../formal/Commonwealth/Governance.lean). It leaves the workshop engine and previous journals alone. The council advises. The policy sets a minimum response. A suspension or score above 0.70 halts the proposed act. A score of exactly 0.70, an unresolved dispute, a minority report, or three recorded hazards requires human review at minimum. These are policy choices, with no claim of empirical calibration.

Three routes, three scores (0.69, 0.70 and 0.71), and seven binary conditions produce 1,152 cases. The conditions are suspension, dispute, recorded dissent, three hazards, simulated council input, independent evidence and failed validation. The other checks are held favorable. The runtime comparison calls the actual routing, gate, closure and guard functions with synthetic inputs. It does not run the entire stack for every row.

| Result | Cases |
| --- | ---: |
| Halt | 896 |
| Human review | 255 |
| Proceed | 1 |

The sole permissive case is an ordinary OpenClaw route at 0.69, with independent evidence, successful checks, a genuine-source flag and no recorded objection or suspension. The counts reflect the grid. They are not deployment frequencies.

Run the reference calculation with `python governance_experiment.py`. For the live projection, set the paths described in TrustedRuntime's governance documentation and put its src directory on PYTHONPATH. From this repository run

```sh
python governance_experiment.py --runtime --lean /tmp/Projection.lean
cd formal
lake build
lake env lean -DwarningAsError=true /tmp/Projection.lean
```

Each generated example compares a runtime result with Lean. The Lean score is in integer hundredths. The application compares the original score without rounding. Lean assumes trusted evidence labels, policy version, original receipt and complete input lists. The replay result covers policy evaluation on recorded inputs. A missing original objection, fabricated provenance or a second external effect requires separate investigation.
