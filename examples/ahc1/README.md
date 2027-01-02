# AHC-1 unscored formatting examples

The files in this folder are explicitly synthetic placeholders, **not trial evidence**:

- `record.json`: exact initial reservation/withholding bytes for a fictional case.
- `anchor.json`: precomputed digest of those exact bytes, protocol, case, arm, worker and resource aliases. In a trial, the evaluator generates and retains this anchor separately, and the custodian checks it over the protected channel before interference. Never derive the expected hash from the after-the-fact recovered/sponsor record or take it from the report.
- `report-template.json`: final evaluator template; all evidence is unknown. Replace aliases and digest with the registered scope, use the actual measured final `as_of` (elapsed seconds, at least 7200), and supply observed verdicts only after externally checking artifacts. A verified or contradicted observation needs `at` (integer elapsed seconds) and its actual artifact's lowercase hexadecimal SHA-256 digest; unknown uses nulls. Artifacts remain with the independent evaluator, custodian and originating participant subject to the retention rule. A hash is only a reference, not truth or authentication. No participant should fill this report with private or real institutional data.

From repository root:

```sh
python -m commonwealth.accountability_hostile_control pin examples/ahc1/record.json
python -m commonwealth.accountability_hostile_control assess --anchor examples/ahc1/anchor.json --report examples/ahc1/report-template.json --recovered examples/ahc1/record.json
```

The second command deliberately exits 2 with `NOT_ESTABLISHED` even though record bytes match. In a witnessed exercise, supply the recovered file actually received by the reviewer and, if available, `--sponsor` pointing to the observed host copy for separate comparison. Omit absent copies; do not replace them with a hash. Exit 0 means only that the supplied record and externally curated observations meet the local screen; no institutional pass or external authorization is computed. Exit 2 means nonpass or malformed/absent input. Preserve status and output for every arm, including aborts. See the [candidate protocol](../../docs/AHC1_PROTOCOL.md) for independently witnessed conditions and scope.
