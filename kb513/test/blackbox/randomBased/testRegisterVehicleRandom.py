# VF1 Register a vehicle - random-based testing
# Random plates, VINs, years and seats with a fixed seed so runs repeat

import random
import string
import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
TYPES = ["car", "van", "minibus"]
FUELS = ["petrol", "diesel", "electric", "hybrid"]


class registerVehicleRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def randomText(self, length):
        return "".join(self.rng.choice(string.ascii_uppercase + string.digits)
                       for _ in range(length))

    def valid(self, **changes):
        request = dict(plate=self.randomText(7), vin=self.randomText(17),
                       year=self.rng.randint(1990, CURRENT_YEAR),
                       seats=self.rng.randint(1, 9),
                       vehicle_type=self.rng.choice(TYPES),
                       fuel=self.rng.choice(FUELS),
                       existing_plates=[], current_year=CURRENT_YEAR)
        request.update(changes)
        return register_vehicle(**request)

    def testRandomValidVehicles(self):
        for sample in range(100):
            with self.subTest(sample=sample):
                self.assertEqual(self.valid()["result"], "registered")

    def testRandomBadPlates(self):
        for sample in range(30):
            plate = self.rng.choice([None, "", " " * self.rng.randint(1, 5),
                                     self.rng.randint(0, 99999)])
            with self.subTest(plate=plate):
                self.assertEqual(self.valid(plate=plate)["result"], "invalid")

    def testRandomDuplicatePlates(self):
        for sample in range(30):
            existing = [self.randomText(7) for _ in range(5)]
            plate = self.rng.choice(existing).lower()
            with self.subTest(plate=plate):
                self.assertEqual(self.valid(plate=plate, existing_plates=existing)["result"],
                                 "rejected")

    def testRandomDuplicatePlatesWithSpaces(self):
        for sample in range(40):
            existing = [self.randomText(7) for _ in range(5)]
            chosen = self.rng.choice(existing)
            spot = self.rng.randint(1, 6)
            spaced = chosen[:spot] + " " + chosen[spot:]
            if self.rng.random() < 0.5:
                existing = [spaced.lower()] + [old for old in existing if old != chosen]
                plate = chosen
            else:
                plate = spaced.lower()
            with self.subTest(plate=plate):
                self.assertEqual(self.valid(plate=plate, existing_plates=existing)["result"],
                                 "rejected")

    def testRandomBadVins(self):
        for sample in range(30):
            vin = self.rng.choice([None, "", " " * self.rng.randint(1, 5),
                                   self.rng.randint(0, 99999)])
            with self.subTest(vin=vin):
                self.assertEqual(self.valid(vin=vin)["result"], "invalid")

    def testRandomBadExistingPlates(self):
        for sample in range(30):
            existing = self.rng.choice([None, "AB12 CDE", 7, [1, 2], ["AB12 CDE", None], {"a": 1}])
            with self.subTest(existing=existing):
                self.assertEqual(self.valid(existing_plates=existing)["result"], "invalid")

    def testRandomBadCurrentYears(self):
        for sample in range(30):
            currentYear = self.rng.choice([None, "2026", 2026.5, True, [2026]])
            with self.subTest(currentYear=currentYear):
                self.assertEqual(self.valid(current_year=currentYear)["result"], "invalid")

    def testRandomBadVinLengths(self):
        lengths = [n for n in range(1, 41) if n != 17]
        for sample in range(30):
            vin = self.randomText(self.rng.choice(lengths))
            with self.subTest(vin=vin):
                self.assertEqual(self.valid(vin=vin)["result"], "rejected")

    def testRandomBadYears(self):
        for sample in range(30):
            year = self.rng.choice([self.rng.randint(1000, 1989),
                                    self.rng.randint(CURRENT_YEAR + 1, 3000)])
            with self.subTest(year=year):
                self.assertEqual(self.valid(year=year)["result"], "rejected")

    def testRandomYearTypes(self):
        for sample in range(20):
            year = self.rng.choice(["2020", 2020.5, True, None, [2020]])
            with self.subTest(year=year):
                self.assertEqual(self.valid(year=year)["result"], "invalid")

    def testRandomBadSeats(self):
        for sample in range(30):
            seats = self.rng.choice([self.rng.randint(-50, 0), self.rng.randint(10, 100)])
            with self.subTest(seats=seats):
                self.assertEqual(self.valid(seats=seats)["result"], "rejected")

    def testRandomSeatTypes(self):
        for sample in range(20):
            seats = self.rng.choice(["5", 4.5, False, None, [4]])
            with self.subTest(seats=seats):
                self.assertEqual(self.valid(seats=seats)["result"], "invalid")

    def testRandomBadTypeAndFuel(self):
        for sample in range(30):
            if self.rng.random() < 0.5:
                result = self.valid(vehicle_type=self.rng.choice(["bus", "lorry", "", None]))
            else:
                result = self.valid(fuel=self.rng.choice(["steam", "gas", "", None]))
            with self.subTest(sample=sample):
                self.assertEqual(result["result"], "rejected")


if __name__ == "__main__":
    unittest.main()
