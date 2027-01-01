# MD1 Age eligibility - symbolic execution testing
# Age is treated as a symbolic value A. Each test below covers one feasible
# path through the symbolic execution tree. The path condition is written
# above each test and the input is a value that satisfies it.

import unittest

from drivers.age import checkAgeEligibility


class ageSymbolicTests(unittest.TestCase):

    # Path 1: A is None
    def testP1Missing(self):
        self.assertEqual(checkAgeEligibility(None)["reason"], "Age is missing.")

    # Path 2: A not None AND (A is bool OR A not int/float)
    def testP2NotANumber(self):
        self.assertEqual(
            checkAgeEligibility("abc")["reason"], "Age must be a number."
        )

    # Path 3: A is a number AND A is float AND A not whole
    def testP3NotWhole(self):
        self.assertEqual(
            checkAgeEligibility(40.5)["reason"], "Age must be a whole number."
        )

    # Path 4: A is a whole number AND A < 0
    def testP4Negative(self):
        self.assertEqual(
            checkAgeEligibility(-1)["reason"], "Age cannot be negative."
        )

    # Path 5: A is a whole number AND A >= 0 AND A > 100
    def testP5TooHigh(self):
        self.assertEqual(
            checkAgeEligibility(101)["reason"], "Age is not realistic."
        )

    # Path 6: 0 <= A <= 100 AND A < 21
    def testP6Rejected(self):
        self.assertEqual(checkAgeEligibility(20)["result"], "rejected")

    # Path 7: 21 <= A <= 24
    def testP7YoungDriver(self):
        result = checkAgeEligibility(21)
        self.assertEqual(result["result"], "normalCarsOnly")
        self.assertIn("21 to 24", result["reason"])

    # Path 8: 25 <= A <= 29
    def testP8Under30(self):
        result = checkAgeEligibility(29)
        self.assertEqual(result["result"], "normalCarsOnly")
        self.assertIn("30 or over", result["reason"])

    # Path 9: 30 <= A <= 100
    def testP9AllCars(self):
        self.assertEqual(checkAgeEligibility(30)["result"], "allCars")


if __name__ == "__main__":
    unittest.main()
