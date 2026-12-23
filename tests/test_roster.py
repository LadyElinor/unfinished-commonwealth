from unittest import TestCase
from itertools import combinations
from commonwealth.roster import Source, reconcile
from commonwealth.truthfulness import Finding, YES


def src(name, ids, owner=None):
    return Source("town-week-1", name, owner or name, tuple(ids))


class RosterTests(TestCase):
    def test_exhaustive_omissions(self):
        ids = "abcd"
        subsets = [s for n in range(5) for s in combinations(ids, n)]
        for a in subsets:
            for b in subsets:
                office, external = src("office", a), src("external", b)
                partial = reconcile(office, [external])
                self.assertEqual(partial["missing"], sorted(set(b)-set(a)))
                self.assertIsNone(partial["population_bounds"][1])
                full = reconcile(office, [external], attested_frame=src("frame", ids))
                self.assertEqual(full["missing"], sorted(set(ids)-set(a)))
                self.assertEqual(full["population_bounds"], [0, 4])

    def test_shared_blind_spot(self):
        result = reconcile(src("office", "ab"), [src("other", "ab")])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["coverage"], "unresolved")
        self.assertIsNone(result["population_bounds"][1])

    def test_copies(self):
        a, b = src("office", "a"), src("other", "b")
        self.assertEqual(reconcile(a, [b]), reconcile(a, [b, b]))
        with self.assertRaises(ValueError):
            reconcile(a, [b, src("other", "c")])

    def test_removed_loss(self):
        r = reconcile(src("office", "a"), [], [Finding("b", YES, YES, YES, YES, harm=7)],
                      baseline=[src("old", "ab", "office")])
        self.assertEqual(r["removed"], ["b"])
        self.assertEqual(r["candidate_audit"]["decisions"]["b"]["owed"], 7)
        self.assertEqual(r["population_bounds"], [1, None])

    def test_contested_frame(self):
        r = reconcile(src("office", "a"), [src("appeal", "c")],
                      attested_frame=src("frame", "ab"))
        self.assertEqual(r["outside_frame"], ["c"])
        self.assertEqual(r["coverage"], "unresolved")
        with self.assertRaises(ValueError):
            reconcile(src("office", "a"), [], attested_frame=src("copy", "a", "office"))

    def test_scope(self):
        with self.assertRaises(ValueError):
            reconcile(src("office", "a"), [Source("other", "b", "c", ("a",))])

    def test_hidden_census(self):
        from roster_experiment import run
        counts = run()
        self.assertEqual(counts["pairs"], 256)
        self.assertEqual(counts["recovered_any"], 175)
        self.assertEqual(counts["still_missing"], 175)
        self.assertEqual(counts["identical_incomplete"], 15)
        self.assertEqual(counts["uncovered_despite_no_new_name"], 65)
        self.assertEqual(counts["missed_with_complete_frame"], 0)
