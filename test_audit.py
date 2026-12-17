import unittest
import numpy as np
from audit import assess, partitions, radius
from review import review_required


class TestAudit(unittest.TestCase):
    def test_split(self):
        rows = np.concatenate(partitions(442, 42))
        np.testing.assert_array_equal(np.sort(rows), np.arange(442))

    def test_order_statistic(self):
        self.assertEqual(radius(np.arange(1, 11)), 10)
        self.assertTrue(np.isinf(radius([1, 2])))

    def test_replay(self):
        self.assertEqual(assess(), assess())

    def test_subgroups(self):
        r = assess()
        for prefix in ["age", "sex"]:
            groups = [v for k, v in r["groups"].items() if k.startswith(prefix)]
            self.assertEqual(sum(g["n"] for g in groups), r["clean"]["n"])
            self.assertEqual(sum(g["covered"] for g in groups), r["clean"]["covered"])

    def test_review(self):
        names = ["s2", "s3", "bmi", "s1", "s5", "s4", "s6"]
        x = np.ones((3, 7))
        x[0, 2] = np.nan
        x[1, 6] = np.inf
        np.testing.assert_array_equal(review_required(x, names), [True, True, False])

    def test_schema(self):
        with self.assertRaises(ValueError):
            review_required([[1]], ["age"])
