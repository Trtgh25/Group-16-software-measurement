# MD3 Years licence held - symbolic execution testing
# Symbolic inputs: A age, I issue date, K category, T today, V DVLA code.
# Y is the whole years between I and T. Each test covers one feasible path
# through the symbolic execution tree, with its path condition above it.

import unittest
from datetime import date, datetime

from drivers.yearsHeld import checkYearsHeld

TODAY = date(2026, 12, 16)


class yearsHeldSymbolicTests(unittest.TestCase):

    def result(self, age=30, issue=date(2020, 1, 1), category="normal",
               today=TODAY, code=None):
        return checkYearsHeld(age, issue, category, today, code)

    # Path 1: A is not a whole number, or A outside 0 to 100
    def testP1BadAge(self):
        self.assertEqual(self.result(age=30.0)["result"], "invalid")
        self.assertEqual(self.result(age=101)["result"], "invalid")

    # Path 2: A valid AND T not exactly a date
    def testP2BadToday(self):
        self.assertEqual(self.result(today="today")["result"], "invalid")
        self.assertEqual(
            self.result(today=datetime(2026, 12, 16, 9, 0))["result"], "invalid"
        )

    # Path 3: T valid AND K not in {normal, special}
    def testP3BadCategory(self):
        self.assertEqual(self.result(category="suv")["result"], "invalid")

    # Path 4: K valid AND I is None AND V not non-blank text
    def testP4NoIssueNoCode(self):
        self.assertEqual(self.result(issue=None)["result"], "rejected")
        self.assertEqual(self.result(issue=None, code=" ")["result"], "rejected")

    # Path 5: K valid AND I is None AND V is non-blank text
    def testP5NoIssueWithCode(self):
        self.assertEqual(self.result(issue=None, code="C1")["result"], "pending")

    # Path 6: I given AND I not exactly a date
    def testP6IssueNotDate(self):
        self.assertEqual(self.result(issue=20200101)["result"], "invalid")
        self.assertEqual(
            self.result(issue=datetime(2020, 1, 1, 9, 0))["result"], "invalid"
        )

    # Path 7: I a date AND I > T
    def testP7FutureIssue(self):
        self.assertIn("future", self.result(issue=date(2026, 12, 17))["reason"])

    # Path 8: I <= T AND Y > A - 17
    def testP8IssuedTooYoung(self):
        self.assertIn(
            "turned 17", self.result(age=21, issue=date(2020, 1, 1))["reason"]
        )

    # Path 9: Y <= A - 17 AND A < 25 AND Y < 2
    def testP9YoungNotLongEnough(self):
        self.assertIn(
            "long enough", self.result(age=22, issue=date(2025, 6, 1))["reason"]
        )

    # Path 10: Y <= A - 17 AND A >= 25 AND Y < 1
    def testP10OlderNotLongEnough(self):
        self.assertEqual(
            self.result(issue=date(2026, 6, 1))["result"], "rejected"
        )

    # Path 11: Y meets the minimum AND Y < 2 AND K = special
    def testP11SpecialUnderTwo(self):
        self.assertIn(
            "Special",
            self.result(issue=date(2025, 6, 1), category="special")["reason"],
        )

    # Path 12: Y meets the minimum AND Y < 2 AND K = normal
    def testP12NormalUnderTwo(self):
        self.assertEqual(
            self.result(issue=date(2025, 6, 1))["result"], "normalCarsOnly"
        )

    # Path 13: Y meets the minimum AND Y >= 2
    def testP13AllCars(self):
        self.assertEqual(self.result()["result"], "allCars")


if __name__ == "__main__":
    unittest.main()
