# VF7 Search and filter the fleet - random-based testing
# Random fleets and filters checked against an independent oracle (seeded so runs repeat)

import random
import unittest

from fleet.search_fleet import search_fleet


def expected(fleet, kind, seats, fuel, onlyAvailable, sort):
    """Oracle, written a different way from the real code."""
    out = [v for v in fleet
           if (kind is None or v["type"] == kind)
           and (seats is None or v["seats"] >= seats)
           and (fuel is None or v["fuel"] == fuel)
           and (not onlyAvailable or v["status"] == "available")]
    if sort:
        out = sorted(out, key=lambda v: v[sort])
    return [v["plate"] for v in out]


class searchFleetRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def makeFleet(self):
        fleet = []
        for number in range(self.rng.randint(0, 15)):
            fleet.append({"plate": "P" + str(number).zfill(2),
                          "type": self.rng.choice(["car", "van"]),
                          "seats": self.rng.randint(2, 9),
                          "fuel": self.rng.choice(["petrol", "diesel", "electric"]),
                          "status": self.rng.choice(["available", "booked", "in_maintenance", "out_of_service"]),
                          "price": self.rng.randint(20, 90),
                          "mileage": self.rng.randint(0, 150000)})
        return fleet

    def testRandomSearches(self):
        for sample in range(300):
            fleet = self.makeFleet()
            kind = self.rng.choice([None, "car", "van"])
            seats = self.rng.choice([None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
            fuel = self.rng.choice([None, "petrol", "diesel", "electric"])
            only = self.rng.choice([True, False])
            sort = self.rng.choice([None, "seats", "price", "mileage"])
            with self.subTest(sample=sample):
                result = search_fleet(fleet, kind, seats, fuel, only, sort)
                want = expected(fleet, kind, seats, fuel, only, sort)
                self.assertEqual([v["plate"] for v in result["vehicles"]], want)
                self.assertEqual(result["result"], "found" if want else "none")

    def testRandomFiltersLeftOut(self):
        # Calling with only the fleet must always give every vehicle back
        for sample in range(20):
            fleet = [{"plate": "P" + str(n), "type": self.rng.choice(["car", "van"]), "seats": self.rng.randint(1, 9),
                      "fuel": self.rng.choice(["petrol", "diesel"]), "status": self.rng.choice(["available", "booked"]),
                      "price": self.rng.randint(10, 90), "mileage": self.rng.randint(0, 100000)}
                     for n in range(self.rng.randint(1, 8))]
            with self.subTest(sample=sample):
                result = search_fleet(fleet)
                self.assertEqual(result["result"], "found")
                self.assertEqual(result["vehicles"], fleet)

    def testRandomBadMinSeats(self):
        for sample in range(40):
            bad = self.rng.choice([-self.rng.randint(0, 9), 0, 0.5, 3.5, "2", [2], False])
            with self.subTest(bad=bad):
                self.assertEqual(
                    search_fleet(self.makeFleet(), None, bad, None, False, None)["result"], "invalid")

    def testRandomBadSorts(self):
        for sample in range(40):
            bad = self.rng.choice(["colour", "name", "", "plate", 7, "seat"])
            with self.subTest(bad=bad):
                self.assertEqual(
                    search_fleet(self.makeFleet(), None, None, None, False, bad)["result"], "invalid")

    def testRandomBadFleets(self):
        for sample in range(20):
            bad = self.rng.choice([None, "x", 5, {"a": 1}, (1,)])
            with self.subTest(bad=bad):
                self.assertEqual(search_fleet(bad, None, None, None, False, None)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
