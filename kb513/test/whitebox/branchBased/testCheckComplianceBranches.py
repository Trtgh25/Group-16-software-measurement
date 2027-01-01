# VF8 Check MOT and insurance - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, timedelta

from fleet.check_compliance import check_compliance

TODAY = date(2026, 12, 26)


def day(n):
    return TODAY + timedelta(days=n)


def check(age=5, mot=day(100), insurance=day(100), today=TODAY):
    return check_compliance(age, mot, insurance, today)


class checkComplianceBranchTests(unittest.TestCase):

    # Branch 1 true via the first operand: today is not a date
    def testTodayNotDate(self):
        self.assertEqual(check(today="today")["reason"],
                         "Today and the insurance expiry must be real dates.")

    # Branch 1 true via the second operand: insurance expiry is not a date
    def testInsuranceNotDate(self):
        self.assertEqual(check(insurance=None)["result"], "invalid")

    # Branch 2 true via the first operand: age is not a number
    def testAgeNotNumber(self):
        self.assertEqual(check(age="old")["reason"], "Vehicle age must be 0 or more.")

    # Branch 2 true via the second operand: age is negative
    def testAgeNegative(self):
        self.assertEqual(check(age=-2)["result"], "invalid")

    # Branch 3 true: an MOT is needed but the date is missing
    def testMotMissing(self):
        self.assertEqual(check(mot=None)["reason"], "MOT expiry must be a real date.")

    # Branch 3 false because the vehicle is new, so no MOT is needed (first operand false)
    def testNewVehicleSkipsMot(self):
        self.assertEqual(check(age=1, mot=None)["result"], "ok")

    # MOT branches: expired, runs out soon, fine
    def testMotExpired(self):
        self.assertEqual(check(mot=day(-3))["reason"], "MOT has expired.")

    def testMotWarning(self):
        self.assertEqual(check(mot=day(10))["reason"], "MOT runs out within 30 days.")

    def testMotFine(self):
        self.assertEqual(check(mot=day(60))["result"], "ok")

    # Insurance branches: expired, runs out soon, fine
    def testInsuranceExpired(self):
        self.assertEqual(check(insurance=day(-3))["reason"], "Insurance has expired.")

    def testInsuranceWarning(self):
        self.assertEqual(check(insurance=day(10))["reason"], "Insurance runs out within 30 days.")

    def testInsuranceFine(self):
        self.assertEqual(check(insurance=day(60))["result"], "ok")

    # Final branches: blocked, warning, ok
    def testBlocked(self):
        self.assertEqual(check(mot=day(-1))["result"], "blocked")

    def testWarning(self):
        self.assertEqual(check(insurance=day(1))["result"], "warning")

    # Final branch: ok but the MOT check was skipped (under 3 years old)
    def testOkMotSkipped(self):
        self.assertEqual(check(age=1, mot=None)["reason"],
                         "Insurance is in date. MOT check skipped because the vehicle is under 3 years old.")

    def testOk(self):
        self.assertEqual(check()["reason"], "MOT and insurance are in date.")


if __name__ == "__main__":
    unittest.main()
