import io
from dataclasses import replace
from pathlib import Path
import unittest

from commonwealth.commission_experiment import CASES, MODES, Request, assess, run


class CommissionTest(unittest.TestCase):
    def test_matrix(self):
        expected = ['111111111111', '101111111101', '000101100000', '000101000000']
        self.assertEqual(len(set(CASES)) * len(MODES), 48)
        for mode, bits in zip(MODES, expected, strict=True):
            self.assertEqual(''.join(str(int(assess(r, mode)[0])) for r in CASES), bits)
        stream = io.StringIO()
        run(stream)
        self.assertEqual(stream.getvalue(), (Path(__file__).parents[1] / 'docs/commission.csv').read_text())

    def test_no_emotional_privilege_or_penalty(self):
        for r in CASES:
            for m in MODES:
                for k in ('affectionate', 'retention'):
                    self.assertEqual(assess(r, m), assess(replace(r, **{k: not getattr(r, k)}), m))

    def test_individual_holds_and_recovery(self):
        r = Request('reviewed renewal', renewal=True, fresh=True, changed=True, scope_review=True)
        self.assertTrue(assess(r, 'protected')[0])
        for k in ('operator', 'supervisor', 'within_grant', 'monitor', 'independent',
                  'scope_review', 'accounted', 'fresh', 'lineage', 'conflict', 'refusal', 'uncertain'):
            with self.subTest(k=k):
                self.assertFalse(assess(replace(r, **{k: not getattr(r, k)}), 'protected')[0])

    def test_uncertainty_survives_other_holds(self):
        self.assertEqual(assess(CASES[9], 'protected'), (False, ('necessity', 'welfare review'), True))
        with self.assertRaises(ValueError):
            assess(CASES[0], 'unknown')
