# MD1 Age eligibility - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from drivers.age import checkAgeEligibility


class ageConcolicTests(unittest.TestCase):

    # C01 seed: age = 45
    # Path: not None, number, not float, >= 0, <= 100, >= 21, > 24, > 29
    def testC01Seed(self):
        self.assertEqual(checkAgeEligibility(45)["result"], "allCars")

    # C02 flip "age > 29" -> age <= 29 with the rest kept: age = 29
    def testC02FlipOver29(self):
        self.assertIn("30 or over", checkAgeEligibility(29)["reason"])

    # C03 flip "age > 24" -> age <= 24: age = 24
    def testC03FlipOver24(self):
        self.assertIn("21 to 24", checkAgeEligibility(24)["reason"])

    # C04 flip "age >= 21" -> age < 21: age = 20
    def testC04FlipAtLeast21(self):
        self.assertEqual(checkAgeEligibility(20)["result"], "rejected")

    # C05 flip "age <= 100" -> age > 100: age = 101
    def testC05FlipAtMost100(self):
        self.assertEqual(
            checkAgeEligibility(101)["reason"], "Age is not realistic."
        )

    # C06 flip "age >= 0" -> age < 0: age = -1
    def testC06FlipNonNegative(self):
        self.assertEqual(
            checkAgeEligibility(-1)["reason"], "Age cannot be negative."
        )

    # C07 flip "not a non-whole float" -> non-whole float: age = 45.5
    def testC07FlipWholeNumber(self):
        self.assertEqual(
            checkAgeEligibility(45.5)["reason"], "Age must be a whole number."
        )

    # C08 flip "is a number" -> not a number: age = "45"
    def testC08FlipIsNumber(self):
        self.assertEqual(
            checkAgeEligibility("45")["reason"], "Age must be a number."
        )

    # C09 flip "is a number" via the bool operand: age = True
    def testC09FlipBool(self):
        self.assertEqual(
            checkAgeEligibility(True)["reason"], "Age must be a number."
        )

    # C10 flip "not None" -> None
    def testC10FlipNotNone(self):
        self.assertEqual(checkAgeEligibility(None)["reason"], "Age is missing.")


if __name__ == "__main__":
    unittest.main()
