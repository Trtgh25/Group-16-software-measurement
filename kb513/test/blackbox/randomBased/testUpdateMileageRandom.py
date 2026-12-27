# VF6 Update vehicle mileage - random-based testing
# Random readings checked against an independent oracle (seeded so runs repeat)

import random
import unittest

from fleet.update_mileage import update_mileage


def expectedFlag(vehicle, fuel, since):
    limit = {"car": 10000, "van": 7500, "minibus": 7500}[vehicle]
    if fuel == "electric":
        limit = limit * 3 / 2
    left = limit - since
    if left < 0:
        return "service needed"
    if left <= 500:
        return "service soon"
    return "none"


class updateMileageRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomGoodUpdates(self):
        for sample in range(300):
            vehicle = self.rng.choice(["car", "van", "minibus"])
            fuel = self.rng.choice(["petrol", "diesel", "electric", "hybrid"])
            current = self.rng.randint(0, 40000)
            last = self.rng.randint(0, current)
            jump = self.rng.randint(0, 1500)
            new = current + jump
            with self.subTest(sample=sample):
                result = update_mileage(vehicle, fuel, "available", current, new, last)
                self.assertEqual(result["result"], "updated")
                self.assertEqual(result["suspicious"], jump > 1000)
                self.assertEqual(result["service_flag"], expectedFlag(vehicle, fuel, new - last))

    def testRandomNearServiceLimit(self):
        for sample in range(200):
            vehicle = self.rng.choice(["car", "van", "minibus"])
            fuel = self.rng.choice(["petrol", "electric"])
            base = {"car": 10000, "van": 7500, "minibus": 7500}[vehicle]
            limit = base * 3 / 2 if fuel == "electric" else base
            new = int(limit) + self.rng.randint(-800, 800)
            with self.subTest(sample=sample):
                result = update_mileage(vehicle, fuel, "available", new - 5, new, 0)
                self.assertEqual(result["service_flag"], expectedFlag(vehicle, fuel, new))

    def testRandomLowerReadings(self):
        for sample in range(60):
            current = self.rng.randint(1, 50000)
            new = current - self.rng.randint(1, current)
            with self.subTest(sample=sample):
                self.assertEqual(
                    update_mileage("car", "petrol", "available", current, new, 0)["result"], "rejected")

    def testRandomRetired(self):
        for sample in range(40):
            current = self.rng.randint(0, 50000)
            status = self.rng.choice(["retired", "Retired", " RETIRED "])
            with self.subTest(sample=sample):
                self.assertEqual(
                    update_mileage("van", "diesel", status, current, current + 50, 0)["result"], "rejected")

    def testRandomBadReadings(self):
        for sample in range(60):
            bad = self.rng.choice([-self.rng.randint(1, 9999), "1000", None, [5], 2.5j])
            spot = self.rng.randint(0, 2)
            readings = [2000, 2100, 100]
            readings[spot] = bad
            with self.subTest(bad=bad, spot=spot):
                self.assertEqual(
                    update_mileage("car", "petrol", "available", *readings)["result"], "invalid")

    def testRandomBadVehicles(self):
        for sample in range(30):
            vehicle = self.rng.choice(["bike", "", None, 7, "lorry"])
            with self.subTest(vehicle=vehicle):
                self.assertEqual(
                    update_mileage(vehicle, "petrol", "available", 1000, 1100, 0)["result"], "invalid")

    def testRandomLastServiceTooHigh(self):
        for sample in range(40):
            current = self.rng.randint(0, 50000)
            last = current + self.rng.randint(1, 5000)
            with self.subTest(sample=sample):
                self.assertEqual(
                    update_mileage("car", "petrol", "available", current, current + 10, last)["result"],
                    "invalid")


if __name__ == "__main__":
    unittest.main()
