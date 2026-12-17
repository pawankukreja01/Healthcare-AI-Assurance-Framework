import os
import unittest
import numpy as np
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
from audit import assess
from classification import benchmark, metrics, split


class TestAssessment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = assess()
        cls.models = benchmark()

    def test_positive_convention(self):
        _, _, train, test = split()
        self.assertEqual((len(test), sum(test), sum(test)+sum(train)), (143,53,212))

    def test_confusion(self):
        m = metrics(np.array([0,1,1,0]), np.array([.1,.5,.4,.9]),.5)
        self.assertEqual([m[k] for k in ["tp","fp","fn","tn"]],[1,1,1,1])

    def test_scaling(self):
        x,*_ = split()
        np.testing.assert_allclose(x.mean(axis=0),0,atol=1e-12)

    def test_calibration(self):
        for m in self.models.values():
            self.assertEqual(sum(t["n"] for t in m["calibration"]),143)
            self.assertTrue(0 <= m["brier"] <= 1)

    def test_sweep(self):
        for m in self.models.values():
            grid = m["thresholds"]
            self.assertEqual(len(grid),19)
            for a,b in zip(grid,grid[1:]):
                self.assertLessEqual(a["fn"],b["fn"])
                self.assertGreaterEqual(a["fp"],b["fp"])

    def test_shap(self):
        self.assertLess(self.r["explanation"]["reconstruction_error"],1e-10)

    def test_intersections(self):
        self.assertEqual(sum(g["n"] for g in self.r["intersections"].values()),111)

    def test_withholding(self):
        for row in self.r["review"]:
            self.assertEqual(row["scored"]+row["reviewed"],111)
            self.assertAlmostEqual(row["same_rows_delta"],0)
            self.assertEqual(row["reviewed"],round(row["pct"]*111/100))

    def test_concentrated_outage(self):
        rates=self.r["review"][4]["rates"]
        self.assertEqual(rates["age under 50"],0)
        self.assertAlmostEqual(rates["age 50+"],28/53)
