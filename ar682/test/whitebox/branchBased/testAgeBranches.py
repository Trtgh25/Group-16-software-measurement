# MD1 Age eligibility - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from drivers.age import checkAgeEligibility


class ageBranchTests(unittest.TestCase):

    # Branch 1 true: age is None
    def testMissingAge(self):
        self.assertEqual(checkAgeEligibility(None)["reason"], "Age is missing.")

    # Branch 2 true via the first operand: age is a bool
    def testBoolAge(self):
        self.assertEqual(
            checkAgeEligibility(True)["reason"], "Age must be a number."
        )

    # Branch 2 true via the second operand: age is not a number
    def testTextAge(self):
        self.assertEqual(
            checkAgeEligibility("30")["reason"], "Age must be a number."
        )

    # Branch 3 true: float that is not whole
    def testNonWholeFloat(self):
        self.assertEqual(
            checkAgeEligibility(25.5)["reason"], "Age must be a whole number."
        )

    # Branch 3 false via the second operand: whole float continues
    def testWholeFloat(self):
        self.assertEqual(checkAgeEligibility(25.0)["result"], "normalCarsOnly")

    # Branch 4 true: negative
    def testNegative(self):
        self.assertEqual(
            checkAgeEligibility(-5)["reason"], "Age cannot be negative."
        )

    # Branch 5 true: over 100
    def testOverHundred(self):
        self.assertEqual(
            checkAgeEligibility(150)["reason"], "Age is not realistic."
        )

    # Branch 6 true: under 21
    def testUnder21(self):
        self.assertEqual(checkAgeEligibility(18)["result"], "rejected")

    # Branch 7 true: 21 to 24
    def testYoungDriver(self):
        result = checkAgeEligibility(23)
        self.assertEqual(result["result"], "normalCarsOnly")
        self.assertIn("21 to 24", result["reason"])

    # Branch 8 true: 25 to 29
    def testUnder30(self):
        result = checkAgeEligibility(27)
        self.assertEqual(result["result"], "normalCarsOnly")
        self.assertIn("30 or over", result["reason"])

    # Branch 8 false: 30 and over
    def testAllCars(self):
        self.assertEqual(checkAgeEligibility(35)["result"], "allCars")


if __name__ == "__main__":
    unittest.main()
