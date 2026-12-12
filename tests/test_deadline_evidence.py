import json
import unittest
from importlib.util import find_spec
from pathlib import Path

from commonwealth.remediation_v1.opportunity import assess
from commonwealth.remediation_v1.review import review

ROOT = Path(__file__).resolve().parents[1] / "examples"


@unittest.skipUnless(find_spec("geometric_reasoner"), "optional GeometricReasoner")
class DeadlineEvidence(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((ROOT / "deadline-packet.json").read_text())
        self.data = json.loads((ROOT / "deadline-evidence.json").read_text())

    def result(self):
        out = assess(self.packet, self.data, as_of=12)
        self.assertEqual(out["review"], review(self.packet, as_of=12))
        self.assertEqual(out["latest_start"], 8)
        return out["opportunity"]["finding"]["status"]

    def test_personal_knowledge(self):
        self.assertEqual(self.result(), "Supported")
        ack = self.data["accounts"][-1]
        self.packet["records"][-1]["at"] = 11
        for tick in [9, 11]:
            ack["at"] = tick
            self.assertEqual(self.result(), "Conditional")
        self.data["accounts"].pop()
        self.assertEqual(self.result(), "Conditional")
        self.data["accounts"].clear()
        self.assertEqual(self.result(), "Unknown")

    def test_guardrails(self):
        self.packet["options"][0]["authority_ref"] = None
        self.assertEqual(self.result(), "Unknown")
        for key, value in [("officer", "other"), ("record", "sent"), ("at", 9)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                row = self.data["accounts"][0]
                self.data["accounts"][0] = {**row, key: value}
                try:
                    self.result()
                finally:
                    self.data["accounts"][0] = row
