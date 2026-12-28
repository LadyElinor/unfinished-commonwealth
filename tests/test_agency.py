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

    def test_ai_renewal_handoff_cases(self):
        # Synthetic cases derived from the CSU/Solano documentation.
        # An archive is present but the destination cannot use required work.
        archive_only = example(replace(base, restored=False))
        self.assertTrue(archive_only["barrier"])
        self.assertFalse(archive_only["ready"])
        # A new institutional account in the same control group is not an
        # independently controlled successor, even if the task works there.
        same_vendor = example(replace(base, group="old"))
        self.assertFalse(same_vendor["usable"])
        self.assertFalse(same_vendor["ready"])
        # Six days without guaranteed service: inclusive last day 10, start 17.
        delayed = example(replace(base, starts=17))
        self.assertEqual(delayed["bridge_days"], 6)
        self.assertFalse(delayed["ready"])
        # An export limited for privacy is sufficient if the actual task and
        # all chosen support survive, and the successor is independent.
        safe = example()
        self.assertTrue(safe["ready"])
        self.assertFalse(safe["barrier"])
        # A privacy-mismatched comparator cannot establish a barrier.
        uncertain = example(replace(base, restored=False), matched=False)
        self.assertIsNone(uncertain["barrier"])
        # A person choosing to stay retains a usable option, without transfer.
        stay = example(requested=False)
        self.assertTrue(stay["usable"])
        self.assertFalse(stay["barrier"])
        self.assertFalse(stay["ready"])
