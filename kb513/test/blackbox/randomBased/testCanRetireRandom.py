# VF9 Retire a vehicle - random-based testing
# Random vehicles checked against an independent oracle (seeded so runs repeat)

import random
import unittest

from fleet.can_retire import can_retire


def expected(age, mileage, fuel, repair, value, status, bookings):
    """Oracle, written a different way from the real code."""
    if status == "retired":
        return "rejected"
    if bookings:
        return "rejected"
    limit = 200000 if fuel == "electric" else 150000
    reasons = [age > 12, mileage > limit, repair > value * 0.6 + 1e-9]
    return "retire" if any(reasons) else "keep"


class canRetireRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomVehicles(self):
        for sample in range(400):
            age = self.rng.randint(0, 20)
            fuel = self.rng.choice(["petrol", "diesel", "electric", "hybrid"])
            limit = 200000 if fuel == "electric" else 150000
            mileage = max(0, limit + self.rng.randint(-60000, 60000))
            value = self.rng.randint(500, 40000)
            repair = int(value * 0.6) + self.rng.randint(-1500, 1500)
            repair = max(0, repair)
            status = self.rng.choice(["available", "booked", "in_maintenance", "out_of_service", "retired"])
            bookings = self.rng.choice([True, False])
            with self.subTest(sample=sample):
                result = can_retire(age, mileage, fuel, repair, value, status, bookings)
                self.assertEqual(result["result"],
                                 expected(age, mileage, fuel, repair, value, status, bookings))

    def testRandomPennies(self):
        # Values and repair costs in whole pennies, with the answer worked out in whole pennies
        for sample in range(400):
            valuePence = self.rng.randint(100, 5000000)
            repairPence = max(0, (valuePence * 6) // 10 + self.rng.randint(-3, 3))
            with self.subTest(sample=sample, valuePence=valuePence, repairPence=repairPence):
                result = can_retire(5, 1000, "petrol", repairPence / 100, valuePence / 100, "available", False)
                moreThanSixty = repairPence * 10 > valuePence * 6
                self.assertEqual(result["result"], "retire" if moreThanSixty else "keep")

    def testRandomBadNumbers(self):
        for sample in range(60):
            bad = self.rng.choice([-self.rng.randint(1, 500), "100", None, [4]])
            spot = self.rng.randint(0, 3)
            args = [5, 50000, "petrol", 1000, 10000, "available", False]
            args[[0, 1, 3, 4][spot]] = bad
            with self.subTest(bad=bad, spot=spot):
                self.assertEqual(can_retire(*args)["result"], "invalid")

    def testRandomZeroValue(self):
        for sample in range(20):
            value = self.rng.choice([0, 0.0, -self.rng.randint(1, 5000)])
            with self.subTest(value=value):
                self.assertEqual(
                    can_retire(5, 1000, "petrol", 100, value, "available", False)["result"], "invalid")

    def testRandomBadBookingFlags(self):
        for sample in range(20):
            flag = self.rng.choice([None, "no", 0, 1, [True]])
            with self.subTest(flag=flag):
                self.assertEqual(
                    can_retire(5, 1000, "petrol", 100, 5000, "available", flag)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
