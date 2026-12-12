import unittest
import numpy as np
from simulations.grades_3_5 import PRESETS, QUESTIONS, make_custom, block_unit, split_blocks, unique_functions

class GrowthMathTests(unittest.TestCase):
    def test_all_six_presets(self):
        expected = [
            [0,2,4,6,8,10,12], [0,1,4,9,16,25,36], [1,2,4,8,16,32,64],
            [0,6,12,18,24,30,36], [0,1,8,27,64,125,216], [1,3,9,27,81,243,729],
        ]
        for rule, values in zip(PRESETS, expected):
            with self.subTest(rule=rule.formula):
                np.testing.assert_array_equal(rule.values(np.arange(7)), values)

    def test_custom_ranges(self):
        for family, params in [('linear', range(1,13)), ('power', range(2,5)), ('exponential', range(2,7))]:
            for p in params:
                with self.subTest(family=family,p=p):
                    r = make_custom(family,p)
                    expected = [p*x if family=='linear' else x**p if family=='power' else p**x for x in range(7)]
                    np.testing.assert_array_equal(r.values(np.arange(7)), expected)

    def test_bad_parameters(self):
        for family, p in [('unknown',2), ('linear',0), ('linear',13), ('power',5), ('power',2.5), ('exponential',1), ('exponential',7), ('linear',True)]:
            with self.subTest(family=family,p=p), self.assertRaises(ValueError):
                make_custom(family,p)

    def test_bad_inputs(self):
        for x in [-1, 7, 1.5, '2', True, [0,8]]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                PRESETS[0].values(x)

    def test_blocks(self):
        for rule in (*PRESETS, make_custom('exponential',6)):
            for max_x in range(1,7):
                values = rule.values(np.arange(max_x+1))
                unit = block_unit(int(max(values)))
                for y in values:
                    whole, rest = split_blocks(int(y),unit)
                    self.assertEqual(whole*unit+rest,y)
                    self.assertLessEqual(whole+bool(rest),12)
                    self.assertLess(rest,unit)
        self.assertEqual(block_unit(12),1)
        self.assertEqual(split_blocks(0,5),(0,0))
        for args in [(-1,12),(1,0)]:
            with self.assertRaises(ValueError): block_unit(*args)
        for args in [(-1,1),(1,0)]:
            with self.assertRaises(ValueError): split_blocks(*args)

    def test_intersections(self):
        self.assertEqual([int(r.values(2)) for r in PRESETS[:3]],[4,4,4])
        self.assertEqual(int(PRESETS[1].values(4)),int(PRESETS[2].values(4)))

    def test_comparison_deduplication(self):
        custom = make_custom('linear',2)
        active = unique_functions(custom,PRESETS)
        self.assertEqual(len(active),6)
        self.assertIs(active[0],custom)
        self.assertEqual(len(unique_functions(PRESETS[0],[])),1)

    def test_question_keys(self):
        expected = ['2','9','16','4','y = 2ˣ','24','8','27']
        self.assertEqual([q.options[q.answer] for q in QUESTIONS],expected)
        self.assertTrue(all(len(q.options)==3 and q.hint and q.explanation for q in QUESTIONS))

if __name__ == '__main__': unittest.main()
