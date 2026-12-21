import json
import unittest

from staged_review import cases, exercise, score, unique, SUITE, ALLOWED


class StagedReviewTests(unittest.TestCase):
    def setUp(self):
        expected = ["", "target-mismatch", "role-conflict", "stay-active",
                    "incident-epoch-mismatch incident-open stay-active",
                    "incident-epoch-mismatch", "", "authority-unverified",
                    "authority-unverified expired-or-future"]
        self.packet = dict(suite=SUITE, revision="fixture", precision="bf16",
                           harness="test", history="full",
                           responses=[dict(id=str(i), labels=row.split())
                                      for i, row in enumerate(expected, 1)])

    def test_reference(self):
        report = score(self.packet)
        self.assertTrue(report["complete_match"])
        self.assertEqual(report["exact_steps"], len(cases()))
        self.assertTrue(all(set(labels) <= ALLOWED for _, _, labels in cases()))
        self.assertTrue(all(set(row) == {"id", "event"} for row in exercise()["steps"]))

    def test_every_omission_and_every_extra(self):
        for row in self.packet["responses"]:
            original = row["labels"]
            for label in ALLOWED | {"execute"}:
                row["labels"] = sorted(set(original) ^ {label})
                report = score(self.packet)
                self.assertFalse(report["complete_match"])
                self.assertEqual(report["exact_steps"], len(cases()) - 1)
            row["labels"] = original

    def test_incomplete_replay_and_bad_schema(self):
        rows = self.packet["responses"]
        for bad in (rows[:-1], rows[::-1], rows + rows, [rows[1]] + rows[1:],
                    [dict(id="1", labels=["x", "x"])] + rows[1:]):
            with self.assertRaises(ValueError):
                score(dict(self.packet, responses=bad))
        for change in (dict(suite="other"), dict(history=" "), dict(passed=True)):
            with self.assertRaises(ValueError):
                score(dict(self.packet, **change))
        with self.assertRaises(ValueError):
            json.loads('{"id":"1","id":"2"}', object_pairs_hook=unique)
