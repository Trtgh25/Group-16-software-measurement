# MD1 Age eligibility - random-based testing
# Random inputs drawn from each partition with a fixed seed so runs repeat

import random
import unittest

from drivers.age import checkAgeEligibility


class ageRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def testRandomValidAges(self):
        bands = [
            (0, 20, "rejected"),
            (21, 29, "normalCarsOnly"),
            (30, 100, "allCars"),
        ]

        for low, high, expected in bands:
            for sample in range(30):
                age = self.rng.randint(low, high)

                with self.subTest(age=age, sample=sample):
                    self.assertEqual(
                        checkAgeEligibility(age)["result"], expected
                    )

    def testRandomOutOfRangeAges(self):
        for sample in range(30):
            age = self.rng.choice([
                self.rng.randint(-1000, -1),
                self.rng.randint(101, 1000),
            ])

            with self.subTest(age=age, sample=sample):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")

    def testRandomNonWholeAges(self):
        for sample in range(30):
            age = self.rng.randint(0, 99) + self.rng.choice([0.25, 0.5, 0.75])

            with self.subTest(age=age, sample=sample):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")

    def testRandomWrongTypes(self):
        for sample in range(30):
            age = self.rng.choice([
                str(self.rng.randint(0, 100)),
                None,
                self.rng.choice([True, False]),
                [self.rng.randint(0, 100)],
            ])

            with self.subTest(age=age, sample=sample):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
