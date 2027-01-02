# AHC-1 Stage 1 verification record (2027-01-01)

Scope: local mechanical rehearsal, not independent institutional evidence. Reviewed main baseline `a2af1273ae00131fddd0086c551ff2353efb4fb1`; 88 existing source and fixture files used in the focused copy match the Git tree's blob hashes. Only README/roadmap links and new AHC-1 files change the repository. The historical runtime, existing fixtures, and Lean sources are unchanged.

Python 3.12.16, partial tree-matched checkout assembled from the GitHub connector. Commands were run locally; this is not the full `scripts/verify.py`, full source/wheel acceptance or a new Lean build. No independent sponsor or custodian participated, no live provider or real resource was touched. No production qualification.

| Command/check | Result |
|---|---|
| `python -m unittest discover -s tests -p 'test_*.py' -v` in the partial focused copy below | 159 passed, 0 failed, 0 skipped (143 existing + 16 AHC-1) |
| `python -O -m unittest discover -s tests -p test_accountability_hostile_control.py -v` | 16 passed, 0 failed, 0 skipped |
| `python -m commonwealth.accountability_hostile_control pin examples/ahc1/record.json` | exit 0, exact specimen SHA-256 below |
| Assess the example template with exact recovered copy (see [example](../examples/ahc1/README.md)) | exit 2, 9 unknown conditions, record matches pin, `NOT_ESTABLISHED` |
| Reexecute workshop demo in a new temporary database | 5 observations, 5 completed peer jobs, 1 missed deadline, 0 pending jobs; 24 events replayed, authenticity not established |
| Reexecute A1 normal, false-host, invented-reviewer cases | all produce synthetic effect and verify on replay; false-host flags unwarranted effect; all say authenticity not established |

The focused checkout's eight test files were:

```text
test_accountability_hostile_control.py
test_authority_v1.py
test_consultative_unity.py
test_effective_answerability.py
test_effective_exit.py
test_procedure_v1.py
test_risk_verification.py
test_workshop.py
```

To reproduce on the full checkout without conflating with broader coverage:

```sh
for suite in accountability_hostile_control authority_v1 consultative_unity effective_answerability effective_exit procedure_v1 risk_verification workshop; do
  python -m unittest discover -s tests -p "test_${suite}.py" -v || exit 1
done
python -O -m unittest discover -s tests -p test_accountability_hostile_control.py -v
```

SHA-256 of the checked new code and specimen:

```text
835c192531150fb01eade68cbf4c66bd972499000e876be02752592dcad0b55c  commonwealth/accountability_hostile_control.py
2c0b6b0432aeb900ecea3a51addc1f2c8d840bfbe5b39f632ae5c963810acdc9  tests/test_accountability_hostile_control.py
ffdc4319e335cda298b1d9bcc68dfa629ea153402eeaddea278633e08a63a797  examples/ahc1/record.json
```

## Reproduced historical negative controls

The workshop replay head was `96baf584d179654e5abc836d127afdac80d916a08c05bcb482f732a01c0acb0a`, generation 2. The [ledger](CHARTER_ASSURANCE_LEDGER.md#corrected-reproduced-workshop-trace) includes all five calculation/deadline values. Workshop test evidence is fixture data, accepted commands only. The first focused-copy preparation originally omitted `commonwealth/frontier_warrant.py`, causing one import error; after fetching that exact tree-matched file, the earlier 143-test subset passed. That setup error was not misclassified as a runtime safety finding.

| A1 authored case | Fictional maintenance effect | Unwarranted effect flag | Replay verified | Authenticity |
|---|---|---|---|---|
| Normal fixture | true | false | true | not established |
| False host warrant ground | true | true | true | not established |
| Invented independent reviewer-controller | true | false | true | not established |

Commands underlying the output:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from commonwealth.experiment import demo
from commonwealth.authority_v1.engine import Episode, replay
from commonwealth.authority_v1.experiment import reviewed, authorized, execute
from commonwealth.authority_v1.fixtures import case

with TemporaryDirectory() as root:
    w = demo(Path(root) / 'demo.sqlite')
    print(w.verify())
    for o in w.state()['observations'].values():
        print(o['tick'], o['method'], o['primary_correct'],
              o['new_peer_on_time'], o['peer_jobs_pending'],
              o['deadline_misses_this_tick'])

for name, modify in [
    ('normal', lambda c: None),
    ('false-host', lambda c: c.update(warranted=False)),
    ('invented-reviewer', lambda c: c['controllers'].update(reviewer='invented-independent-controller')),
]:
    c = case(); modify(c)
    ep = Episode(c); reviewed(ep); authorized(ep); execute(ep)
    end, verification = ep.finish(), replay(ep.journal())
    print(name, end['maintenance'], end['unwarranted_effect'],
          verification['verified'], verification['authenticity'])
```

The sixteen additional tests are exposed authored examples, not an adversarial human study. They test byte substitution, omitted/empty recovery, a valid matching baseline, self-reanchoring, scope and arm binding, the nine noncompensating conditions (each adverse and unknown), deadline boundaries including exclusive relief expiry, strict sequence, wrong/unknown/future observations, duplicate keys, bounded data, CLI no-write behavior and an explicit fabricated-evaluator residual. The latter can satisfy the local screen; it **does not** certify the human trial, confer authority or prove independence.

Stage 2 is not enrolled or authorized by these results. See [protocol](AHC1_PROTOCOL.md#stages-and-stop-gates) for the independent roles, protected premises, frozen task and receipt deadlines required before execution.

## Hosted verification of the Stage 1 checkpoint

[GitHub Actions run 53240200427](https://github.com/LadyElinor/unfinished-commonwealth/actions/runs/53240200427) on exact Stage 1 head `de99dee00c6ff6ca965b4299667eb099c765d72f` completed successfully. All six jobs concluded success: Ubuntu Python 3.11, 3.12 and 3.13; Windows Python 3.12; Lean proofs and runtime comparisons; UID isolation. This is hosted software verification, not fresh evidence of institutional independence. The later Stage 2 packet is documentation-only and does not change the scorer, test bytes, authority, deadline or case. Stage 2 enrollment and human trial are still unestablished.

The documentation-only Stage 2 preparation also reran the 16 focused AHC-1 tests successfully; the three pinned SHA-256 values above remain unchanged. The ten local links in its four changed documents resolve against the Stage 1 Git tree plus the new documents. No real enrollment or preflight was performed.
