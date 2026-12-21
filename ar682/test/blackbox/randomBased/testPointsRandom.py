# MD4 Penalty points and endorsements - random-based testing
# Random ages, points and endorsement codes with a fixed seed so runs repeat

import random
import unittest

from drivers.points import checkPointsAndEndorsements

MINOR = ["SP30", "SP50", "CD10", "CD30"]
SERIOUS = ["DR10", "DR20", "DD40", "IN10"]


class pointsRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, age, points, codes):
        if any(code in SERIOUS for code in codes):
            return "rejected"
        if points >= 9:
            return "rejected"
        if age < 25 and points >= 7:
            return "rejected"
        if points <= 3:
            return "allCars"
        return "normalCarsOnly"

    def testRandomDrivers(self):
        for sample in range(150):
            age = self.rng.randint(21, 90)
            points = self.rng.randint(0, 14)
            codes = self.rng.sample(MINOR + SERIOUS, self.rng.randint(0, 2))

            with self.subTest(age=age, points=points, codes=codes):
                self.assertEqual(
                    checkPointsAndEndorsements(age, points, codes, True)["result"],
                    self.expected(age, points, codes),
                )

    def testRandomNoDvlaCode(self):
        for sample in range(30):
            age = self.rng.randint(21, 90)
            points = self.rng.randint(0, 14)

            with self.subTest(age=age, points=points):
                self.assertEqual(
                    checkPointsAndEndorsements(age, points, [], False)["result"],
                    "rejected",
                )

    def testRandomBadPoints(self):
        for sample in range(30):
            points = self.rng.choice([
                -self.rng.randint(1, 20), str(self.rng.randint(0, 9)),
                self.rng.random() * 10, None, False,
            ])

            with self.subTest(points=points):
                self.assertEqual(
                    checkPointsAndEndorsements(30, points, [], True)["result"],
                    "rejected",
                )

    def testRandomInvalidInputs(self):
        for sample in range(40):
            age, codes, dvla = 30, [], True
            choice = self.rng.randint(0, 3)

            if choice == 0:
                age = self.rng.choice([
                    self.rng.randint(101, 300), -self.rng.randint(1, 50),
                    str(self.rng.randint(21, 90)), True,
                ])
            elif choice == 1:
                dvla = self.rng.choice(["yes", 1, None])
            elif choice == 2:
                codes = self.rng.choice(["SP30", None, 30])
            else:
                codes = [self.rng.choice(["", "   ", 10, None])]

            with self.subTest(choice=choice, sample=sample):
                self.assertEqual(
                    checkPointsAndEndorsements(age, 0, codes, dvla)["result"],
                    "invalid",
                )


if __name__ == "__main__":
    unittest.main()
