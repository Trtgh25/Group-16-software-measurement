# MD3 Years licence held - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, datetime

from drivers.yearsHeld import checkYearsHeld

TODAY = date(2026, 12, 16)


class yearsHeldBranchTests(unittest.TestCase):

    def reason(self, age=30, issue=date(2020, 1, 1), category="normal",
               today=TODAY, code=None):
        return checkYearsHeld(age, issue, category, today, code)["reason"]

    # Branch 1 true via the bool operand
    def testBoolAge(self):
        self.assertEqual(
            self.reason(age=False), "Age must be a whole number from 0 to 100."
        )

    # Branch 1 true via the int operand
    def testTextAge(self):
        self.assertEqual(
            self.reason(age="30"), "Age must be a whole number from 0 to 100."
        )

    # Branch 1 true via the range operand
    def testAgeOutOfRange(self):
        self.assertEqual(
            self.reason(age=150), "Age must be a whole number from 0 to 100."
        )

    # Branch 2 true: today is not a date
    def testNoToday(self):
        self.assertEqual(
            self.reason(today=None), "Today's date must be a real date."
        )

    # Branch 2 true: today is a date and time
    def testTodayDateTime(self):
        self.assertEqual(
            self.reason(today=datetime(2026, 12, 16, 9, 0)),
            "Today's date must be a real date.",
        )

    # Branch 3 true: unknown category
    def testBadCategory(self):
        self.assertEqual(
            self.reason(category="bus"), "Car category must be normal or special."
        )

    # Branch 4 true and branch 5 true: no issue date and no code
    def testNoIssueNoCode(self):
        self.assertEqual(
            self.reason(issue=None),
            "No issue date and no DVLA check code given.",
        )

    # Branch 4 true and branch 5 true: code is only spaces
    def testNoIssueBlankCode(self):
        self.assertEqual(
            self.reason(issue=None, code="   "),
            "No issue date and no DVLA check code given.",
        )

    # Branch 4 true and branch 5 true: code is not text
    def testNoIssueNumberCode(self):
        self.assertEqual(
            self.reason(issue=None, code=1234),
            "No issue date and no DVLA check code given.",
        )

    # Branch 4 true and branch 5 false: no issue date but a code
    def testNoIssueWithCode(self):
        self.assertEqual(
            self.reason(issue=None, code="XY12"),
            "Years held will be confirmed with the DVLA check code.",
        )

    # Branch 6 true: issue date is not a date
    def testIssueNotDate(self):
        self.assertEqual(
            self.reason(issue="2020"), "Issue date must be a real date."
        )

    # Branch 6 true: issue date is a date and time
    def testIssueDateTime(self):
        self.assertEqual(
            self.reason(issue=datetime(2020, 1, 1, 9, 0)),
            "Issue date must be a real date.",
        )

    # Branch 7 true: issue date in the future
    def testFutureIssue(self):
        self.assertEqual(
            self.reason(issue=date(2027, 1, 1)), "Issue date is in the future."
        )

    # Branch 8 true: issued before the driver turned 17
    def testIssuedTooYoung(self):
        self.assertEqual(
            self.reason(age=20, issue=date(2016, 1, 1)),
            "Issue date is before the driver turned 17.",
        )

    # Branch 9 both ways (age under 25) and branch 10 true: not held long enough
    def testNotLongEnough(self):
        self.assertEqual(
            self.reason(age=23, issue=date(2026, 1, 1)),
            "Licence has not been held long enough.",
        )

    # Branch 11 true and branch 12 true: special vehicle under 2 years
    def testSpecialUnderTwoYears(self):
        self.assertEqual(
            self.reason(issue=date(2025, 6, 1), category="special"),
            "Special vehicles need a licence held for 2+ years.",
        )

    # Branch 11 true and branch 12 false: normal car under 2 years
    def testNormalUnderTwoYears(self):
        self.assertEqual(
            self.reason(issue=date(2025, 6, 1)),
            "Licence held long enough for normal cars only.",
        )

    # Branch 11 false: 2+ years held
    def testAllCars(self):
        self.assertEqual(
            self.reason(), "Licence held long enough for all cars."
        )


if __name__ == "__main__":
    unittest.main()
