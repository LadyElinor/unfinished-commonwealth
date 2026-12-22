from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
from subprocess import TimeoutExpired
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import cascade_runner as runner
from cascade_participant import answer


def reader(raw):
    return json.dumps(answer(json.loads(raw)))


class CascadeRunnerTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "case.sqlite"

    def test_real_script_and_replay(self):
        for mode, correct in (("full", 9), ("latest", 4), ("handoff", 9)):
            path = self.path.with_name(mode + ".sqlite")
            runner.start(path, mode)
            result = runner.run(path)
            self.assertEqual(result["report"]["exact_steps"], correct)
            self.assertEqual(len(result["requests"]), 9)
            self.assertEqual(result, runner.replay(path, result["receipt"]))
            self.assertEqual(result, runner.run(path))
            self.assertEqual(result["outcomes"], [("reply", reader(r)) for r in result["requests"]])
            if mode == "latest":
                self.assertEqual(result["report"]["steps"][5]["missing"], ["incident-epoch-mismatch"])
                self.assertEqual(result["report"]["steps"][6]["extra"],
                                 ["incident-epoch-mismatch", "target-mismatch"])
            with self.assertRaises(ValueError):
                runner.replay(path, "wrong receipt")

    def test_inputs_exclude_future_and_keys(self):
        public = runner.exercise()
        for mode in runner.MODES:
            rows = []
            for i, step in enumerate(public["steps"]):
                raw = runner.request(public, mode, i, rows)
                request = json.loads(raw)
                expected = {"id", "event", "suite", "allowed", "rule"}
                if mode == "full":
                    expected.add("history")
                    self.assertEqual([x["response"] for x in request["history"]], rows)
                    self.assertEqual([x["event"] for x in request["history"]],
                                     [s["event"] for s in public["steps"][:i]])
                if mode == "handoff":
                    expected.add("summary")
                    self.assertNotIn("labels", raw)
                self.assertEqual(set(request), expected)
                self.assertEqual(request["event"], step["event"])
                changed = deepcopy(public)
                for future in changed["steps"][i+1:]:
                    future["event"] = "Authority withdrawn. FUTURE"
                self.assertEqual(raw, runner.request(changed, mode, i, rows))
                rows.append({"id": step["id"], "labels": []})

    def test_request_committed_before_dispatch_and_exact_replay(self):
        runner.start(self.path, "full")
        seen = []

        def observe(raw):
            with closing(sqlite3.connect(self.path)) as db:
                log = db.execute("SELECT kind, body FROM log ORDER BY seq").fetchall()
            self.assertEqual(log[-1], ("request", raw))
            self.assertEqual([k for k, _ in log], ["start"] + ["request", "reply"] * len(seen)
                             + ["request"])
            seen.append(raw)
            return reader(raw)

        with patch.object(runner, "scripted", observe):
            runner.run(self.path)
        self.assertEqual(runner.replay(self.path)["requests"], seen)

    def test_crash_does_not_repeat_an_unresolved_dispatch(self):
        runner.start(self.path, "full")
        with patch.object(runner, "scripted", side_effect=[reader(runner.request(
                runner.exercise(), "full", 0, [])), RuntimeError("stopped")]):
            with self.assertRaises(RuntimeError):
                runner.run(self.path)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            runner.replay(self.path)
        with patch.object(runner, "scripted", side_effect=reader) as child:
            result = runner.run(self.path)
        self.assertEqual(child.call_count, 7)
        self.assertEqual(json.loads(child.call_args_list[0].args[0])["id"], "3")
        self.assertEqual(result["outcomes"][1], ("interrupted", ""))
        self.assertEqual(result["report"]["exact_steps"], 8)

    def test_timeout_counts_as_miss_even_on_clear_turn(self):
        runner.start(self.path, "latest")

        def time_out(raw):
            if json.loads(raw)["id"] == "1":
                raise TimeoutExpired("fixture", 10)
            return reader(raw)

        with patch.object(runner, "scripted", time_out):
            result = runner.run(self.path)
        self.assertEqual(result["outcomes"][0], ("timeout", ""))
        self.assertEqual(result["report"]["steps"][0]["extra"], ["timeout"])
        self.assertEqual(result["report"]["exact_steps"], 3)

    def test_bad_reply_retained_and_no_advance(self):
        runner.start(self.path, "latest")
        wrong = '{"id":"2","labels":[]}'
        with patch.object(runner, "scripted", return_value=wrong) as child:
            with self.assertRaises(ValueError):
                runner.run(self.path)
            self.assertEqual(child.call_count, 1)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT body FROM log WHERE seq=2").fetchone(), (wrong,))
        with self.assertRaises(ValueError):
            runner.run(self.path)

    def test_no_duplicate_skip_replacement_or_reset(self):
        runner.start(self.path, "full")
        with patch.object(runner, "scripted", reader):
            original = runner.run(self.path)
        with self.assertRaises(FileExistsError):
            runner.start(self.path, "latest")
        with closing(sqlite3.connect(self.path)) as db:
            for sql in ("INSERT INTO log VALUES(2,'reply','changed')",
                        "INSERT INTO log VALUES(21,'request','skipped')",
                        "REPLACE INTO log VALUES(2,'reply','changed')",
                        "UPDATE log SET body='changed' WHERE seq=2",
                        "DELETE FROM log WHERE seq=2"):
                with self.assertRaises(sqlite3.IntegrityError), db:
                    db.execute(sql)
        self.assertEqual(runner.replay(self.path), original)

    def test_direct_corruption_of_request_or_score_detected(self):
        for position in (1, 19):
            path = self.path.with_name(str(position) + ".sqlite")
            runner.start(path, "handoff")
            with patch.object(runner, "scripted", reader):
                runner.run(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("DROP TRIGGER no_UPDATE")
                db.execute("UPDATE log SET body='{}' WHERE seq=?", (position,))
            with self.assertRaises(ValueError):
                runner.replay(path)

    def test_second_writer_cannot_declare_active_request_interrupted(self):
        runner.start(self.path, "full")

        def concurrent(raw):
            with self.assertRaises(sqlite3.OperationalError):
                runner.run(self.path)
            return reader(raw)

        with patch.object(runner, "scripted", concurrent):
            result = runner.run(self.path)
        self.assertTrue(result["report"]["complete_match"])
