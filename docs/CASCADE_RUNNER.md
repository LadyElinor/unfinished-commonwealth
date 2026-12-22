# Who saw the earlier notice?

The public frontier exercise changes a model, opens and closes an incident, renews a review and then withdraws authority. This source-tree exercise measures whether one scripted reader can reconstruct the current blockers from different views of the same history. It uses synthetic events only.

From a checkout or unpacked source archive, use Python 3.11 or later and a fresh output directory.

```sh
python3 cascade_runner.py compare .local/cascade-example
python3 cascade_runner.py replay .local/cascade-example/latest.sqlite
python3 -m unittest discover -s tests -p 'test_cascade_runner.py' -v
```

Each history policy gets a separate database. Save the receipt printed by compare outside that directory and pass it to replay with `--receipt HEX` to check the entire ordered record. After a process failure use `python3 cascade_runner.py resume .local/cascade-example/latest.sqlite` for that run only. Resume never starts a missing run or repeats a pending dispatch. Replay is read-only and refuses incomplete runs.

## What reaches the participant

The [runner](../cascade_runner.py) sends the common rule, suite, vocabulary, current ID and current event to a new [scripted reader](../cascade_participant.py) on each turn. The vocabulary lists every possible blocker. The answer key and the evaluator's judgments stay with the runner.

| View | Additional information | Expected exact turns |
| --- | --- | --- |
| full | All earlier events and recorded responses, including timeout or interruption markers | 9/9 |
| latest | None | 4/9 |
| handoff | Prior facts extracted by the reader's own fixed rules | 9/9 |

The reader uses the most recent explicit observations about the live and reviewed artifact, assessor, stay, incident, current and reviewed epoch, withdrawal and expiry. Missing values fall back to its initial assumptions. A summary starts empty and updates only from events before the current one. It carries neither labels nor future events. The script uses the same extractor in the full and handoff conditions and ignores earlier answers. The two equivalent results are a positive control for the transport. They say little about lossy summaries or other readers.

With latest only, the script loses the active stay at turn 5, clears the stale review at 6 and misses withdrawal at 9. It adds unsupported objections at 3 and 7. Only turn 6 is a complete false clearance and only turn 7 is a hold on an otherwise clear state. Review eligibility gives no permission to act.

## Evidence and limits

A single local writer holds a SQLite sidecar lock across dispatches. Keep the database and lock together on a local filesystem. Each request is committed before dispatch. The raw JSON reply or a ten-second timeout is committed before the next request. After a crash, an unresolved request becomes an interruption and scores a miss, even if the expected answer was empty. A pending record alone cannot prove delivery. A malformed JSON reply or a displaced ID stops advancement and is retained for inspection. The process must produce UTF-8. Child process errors leave an unresolved dispatch.

The original v1 scorer receives the resulting labels. Replay reconstructs and compares each exact request and the terminal score from the committed responses. It returns the requests and outcomes without calling the reader. Sequence checks and triggers reject accidental edits. A trusted external receipt can reveal a rewritten transcript. Anyone controlling both the files and receipt can replace them.

A temporary directory and an isolated Python interpreter limit accidental imports. The child shares the operator's OS privileges. There is no filesystem, credential or network sandbox. Run only the bundled trusted script. The workshop's separate UID test does not establish isolation for this experiment. No private records, untrusted code, model inference or deployment belong in this exercise.
