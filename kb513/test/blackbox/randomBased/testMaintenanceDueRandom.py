# VF5 Check if maintenance is due - random-based testing
# Random vehicles checked against an independent oracle (seeded so runs repeat)

import random
import unittest
from datetime import date, timedelta

from fleet.maintenance_due import maintenance_due

TODAY = date(2026, 12, 21)
RANK = ["OK", "due soon", "overdue", "critical"]


def expected(vehicle, fuel, miles, daysSince):
    """Oracle, written a different way from the real code."""
    limit = {"car": 10000, "van": 7500, "minibus": 7500}[vehicle]
    if fuel == "electric":
        limit = limit * 3 / 2
    left = limit - miles
    if left < -2000:
        byMiles = "critical"
    elif left < 0:
        byMiles = "overdue"
    elif left <= 500:
        byMiles = "due soon"
    else:
        byMiles = "OK"
    daysLeft = 365 - daysSince
    if daysLeft < 0:
        byTime = "overdue"
    elif daysLeft <= 14:
        byTime = "due soon"
    else:
        byTime = "OK"
    return max(byMiles, byTime, key=RANK.index)


class maintenanceDueRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomNearTheLimits(self):
        for sample in range(300):
            vehicle = self.rng.choice(["car", "van", "minibus"])
            fuel = self.rng.choice(["petrol", "diesel", "electric", "hybrid"])
            base = {"car": 10000, "van": 7500, "minibus": 7500}[vehicle]
            limit = base * 3 / 2 if fuel == "electric" else base
            miles = max(0, int(limit) + self.rng.randint(-3000, 3000))
            daysSince = self.rng.randint(0, 420)
            with self.subTest(vehicle=vehicle, fuel=fuel, miles=miles, daysSince=daysSince):
                result = maintenance_due(vehicle, fuel, miles, TODAY - timedelta(days=daysSince), TODAY)
                self.assertEqual(result["result"], expected(vehicle, fuel, miles, daysSince))

    def testRandomAnywhere(self):
        for sample in range(100):
            vehicle = self.rng.choice(["car", "van", "minibus"])
            fuel = self.rng.choice(["petrol", "electric"])
            miles = self.rng.randint(0, 40000)
            daysSince = self.rng.randint(0, 900)
            with self.subTest(sample=sample):
                result = maintenance_due(vehicle, fuel, miles, TODAY - timedelta(days=daysSince), TODAY)
                self.assertEqual(result["result"], expected(vehicle, fuel, miles, daysSince))

    def testRandomBadInputs(self):
        for sample in range(60):
            kind = self.rng.choice(["vehicle", "miles", "date", "future"])
            vehicle, miles, last = "car", 5000, TODAY - timedelta(days=10)
            if kind == "vehicle":
                vehicle = self.rng.choice(["bike", "", None, 9])
            elif kind == "miles":
                miles = self.rng.choice([-self.rng.randint(1, 5000), "100", None, [5]])
            elif kind == "date":
                last = self.rng.choice(["2026-01-01", None, 20260101])
            else:
                last = TODAY + timedelta(days=self.rng.randint(1, 300))
            with self.subTest(kind=kind):
                self.assertEqual(maintenance_due(vehicle, "petrol", miles, last, TODAY)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
