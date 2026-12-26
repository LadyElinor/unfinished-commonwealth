from dataclasses import replace
from unittest import TestCase
from commonwealth.agency import Route, example

base = Route("new", 5, 11)


class AgencyTests(TestCase):
    def test_continuity(self):
        self.assertEqual(example(), dict(usable=True, barrier=False, ready=True,
                                         bridge_days=0, shortfall=0))

    def test_discretion(self):
        for opts in (dict(requested=False), dict(protected=False)):
            self.assertFalse(example(**opts)["ready"])
            self.assertFalse(example(**opts)["barrier"])

    def test_single_barriers(self):
        for opts in (dict(group="old"), dict(accepts=False), dict(complete=False),
                     dict(restored=False), dict(veto=True), dict(starts=12), dict(upfront=6)):
            result = example(replace(base, **opts))
            self.assertTrue(result["barrier"], opts)
            self.assertFalse(result["ready"], opts)

    def test_shortage(self):
        late = replace(base, starts=13)
        self.assertFalse(example(late, alternative=late)["barrier"])
        self.assertFalse(example(late, controls=False)["barrier"])
        self.assertIsNone(example(late, matched=False)["barrier"])
        self.assertFalse(example(late, alternative=late)["ready"])

    def test_no_comparator_veto(self):
        self.assertTrue(example(matched=False)["ready"])
        self.assertTrue(example(controls=False)["ready"])

    def test_examiner(self):
        for x in ("old", "new", "payer", "", "other"):
            result = example(examiner=x, alternative=replace(base, group="other"))
            self.assertIsNone(result["barrier"])
            self.assertFalse(result["ready"])

    def test_repair(self):
        x = replace(base, starts=13, upfront=9)
        self.assertEqual(example(x)["bridge_days"], 2)
        self.assertEqual(example(x)["shortfall"], 4)
        self.assertFalse(example(x, budget=9)["ready"])
        self.assertFalse(example(x, last=12)["ready"])
        self.assertTrue(example(x, last=12, budget=9)["ready"])

    def test_malformed(self):
        for opts in (dict(last=True), dict(budget=-1), dict(protected=None)):
            with self.assertRaises(ValueError):
                example(**opts)

    def test_no_request_still_review(self):
        self.assertTrue(example(replace(base, veto=True), requested=False)["barrier"])
