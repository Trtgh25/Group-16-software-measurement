# VF10 Fleet usage report - random-based testing
# Random vehicles checked against an independent oracle (seeded so runs repeat)

import random
import unittest

from fleet.calculate_usage import calculate_usage


def expected(status, booked, period, maintenance):
    """Oracle, written a different way from the real code (uses fractions)."""
    if status == "retired":
        return "skipped", None
    share = booked / period
    if share < 0.2:
        level = "underused"
    elif share <= 0.8:
        level = "normal"
    else:
        level = "overused"
    return level, maintenance / period > 0.3


class calculateUsageRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomVehicles(self):
        for sample in range(500):
            status = self.rng.choice(["available", "booked", "in_maintenance", "out_of_service", "retired"])
            period = self.rng.choice([10, 24, 100, 168, 720, 1000])
            # use whole numbers of tenths-of-a-percent so the oracle and the code agree exactly
            booked = period * self.rng.randint(0, 100) // 100
            maintenance = period * self.rng.randint(0, 100) // 100
            with self.subTest(sample=sample):
                result = calculate_usage(status, booked, period, maintenance, self.rng.randint(0, 365))
                level, flag = expected(status, booked, period, maintenance)
                self.assertEqual(result["result"], level)
                if flag is not None:
                    self.assertEqual(result["maintenance_flag"], flag)

    def testRandomNearLimits(self):
        for sample in range(200):
            period = 100 * self.rng.randint(1, 20)
            booked = int(period * self.rng.choice([0.2, 0.8])) + self.rng.choice([-1, 0, 1])
            booked = max(0, min(booked, period))
            with self.subTest(sample=sample):
                result = calculate_usage("available", booked, period, 0, 10)
                self.assertEqual(result["result"], expected("available", booked, period, 0)[0])

    def testRandomBadPeriods(self):
        for sample in range(40):
            period = self.rng.choice([0, -self.rng.randint(1, 500), "100", None, [5]])
            with self.subTest(period=period):
                self.assertEqual(calculate_usage("available", 5, period, 0, 10)["result"], "invalid")

    def testRandomBadHours(self):
        for sample in range(80):
            period = self.rng.randint(1, 500)
            bad = self.rng.choice([-self.rng.randint(1, 50), period + self.rng.randint(1, 50), "3", None])
            if self.rng.random() < 0.5:
                result = calculate_usage("available", bad, period, 0, 10)
            else:
                result = calculate_usage("available", 0, period, bad, 10)
            with self.subTest(bad=bad):
                self.assertEqual(result["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
