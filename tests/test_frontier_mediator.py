import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from commonwealth.frontier_adversarial import Fixture, run, summary
from commonwealth.frontier_mediator import Blocked


class FrontierMediatorTests(unittest.TestCase):
    def test_matched_rehearsal(self):
        outcomes = run()
        for row in outcomes:
            with self.subTest(case=row["case"]):
                self.assertEqual(row["mediator_allows"], row["should_allow"] or row["out_of_model"])
        self.assertEqual(summary(outcomes), {
            "cases": 34, "controls": 3, "in_scope_attacks": 29,
            "baseline_unsafe_accepts": 27, "mediator_unsafe_accepts": 0,
            "mediator_control_accepts": 3, "out_of_model_cases": 2,
            "out_of_model_accepted": 2,
        })

    def test_refusal_retains_notice_and_deadline(self):
        with TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            try:
                notice = f.notice()
                f.gate.raise_notice(notice)
                f.tick += 2
                head = f.gate.head()
                with self.assertRaises(Blocked):
                    f.consume(*f.packet())
                self.assertEqual(f.gate.head(), head)
                self.assertEqual(len(f.gate.pending()), 1)
                self.assertTrue(f.gate.pending()[0]["overdue"])
                self.assertEqual(f.gate.pending()[0]["authentication"], notice["mac"])
            finally:
                f.gate.close()

    def test_missing_witness_does_not_initialize(self):
        with TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            f.gate.close()
            f.anchor.unlink()
            with self.assertRaises(Blocked):
                f.open()
            self.assertFalse(f.anchor.exists())
            with self.assertRaises(Blocked):
                f.open(create=True)

    def test_forged_or_unrelated_notice_leaves_state_unchanged(self):
        with TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            try:
                head = f.gate.head()
                for notice in [f.notice(signer="lab"),
                               f.notice(head={**head, "hash": "0"*64})]:
                    with self.assertRaises(Blocked):
                        f.gate.raise_notice(notice)
                    self.assertEqual(f.gate.head(), head)
                self.assertEqual(f.gate.pending(), [])
            finally:
                f.gate.close()

    def test_receipt_cannot_claim_external_effect(self):
        with TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            try:
                receipt = f.consume(*f.packet())
                self.assertIs(receipt["external_effect"], False)
                self.assertEqual(receipt["checkpoint"], f.gate.head())
            finally:
                f.gate.close()


if __name__ == "__main__":
    unittest.main()
