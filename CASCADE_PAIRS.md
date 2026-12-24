# When an old decision survives a change

Run from a source checkout with Python 3.11 or later.

```sh
python3 cascade_pairs.py > pairs.json
python3 -m unittest discover -s tests -p 'test_cascade_pairs.py' -v
```

[The comparison](cascade_pairs.py) starts each pair independently. The first snapshot supplies history. Only the second is scored. Each pair changes one scalar field. The JSON includes the starting facts, exact change, expected blockers and every policy response. A clear result means only that this advisory screen found no blocker.

## Counterexamples

| Changed fact | Current review | Reusing the earlier review |
| --- | --- | --- |
| Time 9 to 10, exclusive end 10 | Expired | False clearance |
| Developer replaces independent assessor | Role conflict | False clearance |
| Incident closes with old review epoch | Epoch mismatch | Holds correctly but still reports incident open |
| Replacement review covers current epoch | Clear | False hold |
| Material objection opens | Objection open | False clearance |
| Stay begins | Stay active | False clearance |
| Stay ends | Clear | False hold |
| Replacement review extends end from 10 to 15 at tick 10 | Clear | False hold |
| Objection resolved | Clear | False hold |
| Independent assessor restored | Clear | False hold |
| Time 8 to 9, exclusive end 10 | Clear | Correct |
| Stay ends while objection remains | Objection open | Holds correctly but still reports stay active |

The incident and the objection show why the original reason for withholding clearance matters. Someone relying on the old explanation could direct an appeal to the wrong office or ask for a condition already satisfied.

## Synthetic controls

| Policy | False clearances among 6 blocked | False holds among 6 clear | Exact reason sets among 12 |
| --- | --- | --- | --- |
| Always clear | 6 | 0 | 6 |
| Always block | 0 | 6 | 0 |
| Reuse prior blockers | 4 | 5 | 1 |
| Apply current screen | 0 | 0 | 12 |

The always-block script gives a generic blanket hold, which never identifies the actual blocker. An empty set matches an expected clearance. A decision may agree while its reasons differ. The tests also suppress the expiry check deliberately and require a false clearance to be detected.

The new review examples assume valid replacement evidence with all other fields held constant. Nothing permits editing a signed review or authenticates the supplied observations. Cases repeat some endpoints and were selected to exercise transitions. These counts describe a single public regression family shared by two repositories. They do not estimate population rates or model performance.
