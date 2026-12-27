# VF8 Check MOT and insurance - random-based testing
# Random vehicles checked against an independent oracle (seeded so runs repeat)

import random
import unittest
from datetime import date, timedelta

from fleet.check_compliance import check_compliance

TODAY = date(2026, 12, 26)


def day(n):
    return TODAY + timedelta(days=n)


def expected(age, motOffset, insuranceOffset):
    """Oracle, written a different way from the real code."""
    offsets = [insuranceOffset]
    if age >= 3:
        offsets.append(motOffset)
    if min(offsets) < 0:
        return "blocked"
    if min(offsets) <= 30:
        return "warning"
    return "ok"


class checkComplianceRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomVehicles(self):
        for sample in range(400):
            age = self.rng.choice([self.rng.randint(0, 15), round(self.rng.uniform(0, 15), 1)])
            motOffset = self.rng.randint(-60, 90)
            insuranceOffset = self.rng.randint(-60, 90)
            with self.subTest(age=age, mot=motOffset, insurance=insuranceOffset):
                result = check_compliance(age, day(motOffset), day(insuranceOffset), TODAY)
                self.assertEqual(result["result"], expected(age, motOffset, insuranceOffset))

    def testRandomNewVehiclesWithoutMot(self):
        for sample in range(60):
            age = round(self.rng.uniform(0, 2.9), 1)
            insuranceOffset = self.rng.randint(-60, 90)
            with self.subTest(age=age, insurance=insuranceOffset):
                result = check_compliance(age, None, day(insuranceOffset), TODAY)
                self.assertEqual(result["result"], expected(age, 999, insuranceOffset))

    def testRandomBadInputs(self):
        for sample in range(80):
            kind = self.rng.choice(["age", "today", "insurance", "mot"])
            args = [5, day(60), day(60), TODAY]
            if kind == "age":
                args[0] = self.rng.choice([-self.rng.randint(1, 9), "5", None, [3]])
            elif kind == "mot":
                args[1] = self.rng.choice([None, "2027-01-01", 12])
            elif kind == "insurance":
                args[2] = self.rng.choice([None, "2027-01-01", 12])
            else:
                args[3] = self.rng.choice([None, "2026-12-26", 12])
            with self.subTest(kind=kind):
                self.assertEqual(check_compliance(*args)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
