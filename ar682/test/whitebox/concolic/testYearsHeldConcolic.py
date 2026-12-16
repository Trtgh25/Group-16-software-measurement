# MD3 Years licence held - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest
from datetime import date, datetime

from drivers.yearsHeld import checkYearsHeld

TODAY = date(2026, 12, 16)


class yearsHeldConcolicTests(unittest.TestCase):

    def result(self, age=30, issue=date(2020, 1, 1), category="normal",
               today=TODAY, code=None):
        return checkYearsHeld(age, issue, category, today, code)

    # C01 seed: age 30, issued 1 Jan 2020, normal car (Y = 6)
    # Path: age valid, today valid, category valid, issue given, real date,
    # not future, Y <= 13, A >= 25 so minimum 1, Y >= 1, Y >= 2
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "allCars")

    # C02 flip "Y >= 2" -> Y = 1 (issued 1 Jun 2025)
    def testC02FlipTwoYears(self):
        self.assertEqual(
            self.result(issue=date(2025, 6, 1))["result"], "normalCarsOnly"
        )

    # C03 from C02 flip "category is normal" -> special
    def testC03FlipCategory(self):
        self.assertIn(
            "Special",
            self.result(issue=date(2025, 6, 1), category="special")["reason"],
        )

    # C04 flip "Y >= minimum" -> Y = 0 (issued 1 Jun 2026)
    def testC04FlipMinimum(self):
        self.assertEqual(
            self.result(issue=date(2026, 6, 1))["result"], "rejected"
        )

    # C05 flip "A >= 25" -> A = 24 with Y = 1, so the 2 year minimum fails
    def testC05FlipAge25(self):
        self.assertIn(
            "long enough", self.result(age=24, issue=date(2025, 6, 1))["reason"]
        )

    # C06 flip "Y <= A - 17" -> A = 20 with Y = 6
    def testC06FlipSeventeen(self):
        self.assertIn("turned 17", self.result(age=20)["reason"])

    # C07 flip "issue <= today" -> issued tomorrow
    def testC07FlipFuture(self):
        self.assertIn("future", self.result(issue=date(2026, 12, 17))["reason"])

    # C08 flip "issue is a date" -> issue as a date and time
    def testC08FlipIssueDate(self):
        self.assertEqual(
            self.result(issue=datetime(2020, 1, 1, 9, 0))["result"], "invalid"
        )

    # C09 flip "issue given" -> None, with a DVLA code
    def testC09FlipIssueGiven(self):
        self.assertEqual(self.result(issue=None, code="Q9")["result"], "pending")

    # C10 from C09 flip "code given" -> code is only spaces
    def testC10FlipCode(self):
        self.assertEqual(self.result(issue=None, code="  ")["result"], "rejected")

    # C11 flip "category valid" -> unknown category
    def testC11FlipCategoryValid(self):
        self.assertEqual(self.result(category="lorry")["result"], "invalid")

    # C12 flip "today is a date" -> today as a date and time
    def testC12FlipToday(self):
        self.assertEqual(
            self.result(today=datetime(2026, 12, 16, 9, 0))["result"], "invalid"
        )

    # C13 flip "age is whole" -> age as text
    def testC13FlipAge(self):
        self.assertEqual(self.result(age="thirty")["result"], "invalid")


    # C14 flip "0 <= age <= 100" -> age 101
    def testC14FlipAgeRange(self):
        self.assertEqual(self.result(age=101)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
