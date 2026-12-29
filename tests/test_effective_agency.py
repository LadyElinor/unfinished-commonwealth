import unittest
from itertools import product

from commonwealth.effective_agency import CHOICES, COMPARISON, OPPORTUNITY, cases, gate, review


class EffectiveAgencyTests(unittest.TestCase):
    def setUp(self):
        self.good = dict.fromkeys(OPPORTUNITY + COMPARISON, True)

    def test_every_single_adverse_or_unknown_field(self):
        for key, value in product(self.good, (False, None)):
            with self.subTest(key=key, value=value):
                r = review(self.good | {key: value})
                expected = "FAIL" if value is False else "OPEN"
                self.assertEqual(r["enlarged_agency"], expected)
                self.assertEqual(r["opportunity"], expected if key in OPPORTUNITY else "PASS")

    def test_failure_precedes_unknown(self):
        for a,b in product(self.good, repeat=2):
            if a != b:
                self.assertEqual(review(self.good | {a: False, b: None})["enlarged_agency"], "FAIL")

    def test_choice_and_confidence_do_not_supply_control(self):
        for choice, confidence in product(CHOICES, (True, False, None)):
            r = review(self.good | {"effective_response": False},
                       choice=choice, confidence_gain=confidence)
            self.assertEqual(r["opportunity"], "FAIL")
            self.assertEqual(r["choice"], choice)
            self.assertEqual(r["confidence_gain"], confidence)
            self.assertEqual(review(self.good, choice=choice,
                                    confidence_gain=confidence)["enlarged_agency"], "PASS")

    def test_claim_and_material_gain_are_separate(self):
        self.assertEqual(review(self.good, material_gain=False)["enlarged_agency"], "PASS")
        self.assertEqual(review(self.good | {"material_nonworsening": False},
                                material_gain=True)["enlarged_agency"], "FAIL")

    def test_empty_unknown_false_true(self):
        for length in range(6):
            for values in product((True, False, None), repeat=length):
                result = ("FAIL" if False in values else "OPEN" if None in values else "PASS")
                self.assertEqual(gate(values), result)

    def test_strict_schema(self):
        for invalid in (0, 1, "true", [], {}):
            with self.assertRaises(ValueError):
                review(self.good | {"safe": invalid})
        with self.assertRaises(ValueError):
            review({k:v for k,v in self.good.items() if k != "safe"})
        with self.assertRaises(ValueError):
            review(self.good | {"confidence_gain": True})

    def test_adversarial_fixtures(self):
        observed = [r["enlarged_agency"] for _,r in cases()]
        self.assertEqual(observed, ["FAIL","FAIL","PASS","FAIL","OPEN","FAIL",
                                    "OPEN","FAIL","FAIL","PASS","FAIL","FAIL","OPEN","FAIL"])


if __name__ == "__main__":
    unittest.main()
