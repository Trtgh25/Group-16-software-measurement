# MD1 Age eligibility - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from drivers.age import checkAgeEligibility


class ageSpecTests(unittest.TestCase):

    # Equivalence partitions: one value from inside each partition
    def testPartitions(self):
        cases = [
            (10, "rejected"),
            (22, "normalCarsOnly"),
            (27, "normalCarsOnly"),
            (45, "allCars"),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                self.assertEqual(checkAgeEligibility(age)["result"], expected)

    # Boundary values on each edge between partitions
    def testBoundaries(self):
        cases = [
            (0, "rejected"),
            (20, "rejected"),
            (21, "normalCarsOnly"),
            (24, "normalCarsOnly"),
            (25, "normalCarsOnly"),
            (29, "normalCarsOnly"),
            (30, "allCars"),
            (100, "allCars"),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                self.assertEqual(checkAgeEligibility(age)["result"], expected)

    # Invalid partition boundaries: just outside the valid range
    def testInvalidBoundaries(self):
        for age in [-1, 101]:
            with self.subTest(age=age):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")

    # Invalid partition: missing or wrong type
    def testInvalidTypes(self):
        for age in [None, "25", True, [25]]:
            with self.subTest(age=age):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")

    # Invalid partition: not a whole number
    def testNonWholeNumbers(self):
        for age in [20.5, 25.5]:
            with self.subTest(age=age):
                self.assertEqual(checkAgeEligibility(age)["result"], "invalid")

    # Whole-number floats are accepted like integers
    def testWholeNumberFloat(self):
        self.assertEqual(checkAgeEligibility(30.0)["result"], "allCars")

    # Every result includes a reason for the customer
    def testReasonGiven(self):
        result = checkAgeEligibility(22)
        self.assertIn("reason", result)
        self.assertTrue(result["reason"])


if __name__ == "__main__":
    unittest.main()
