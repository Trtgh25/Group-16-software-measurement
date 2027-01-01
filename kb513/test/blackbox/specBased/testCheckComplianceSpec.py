# VF8 Check MOT and insurance - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime, timedelta

from fleet.check_compliance import check_compliance

TODAY = date(2026, 12, 26)


def day(n):
    return TODAY + timedelta(days=n)


def check(age=5, mot=100, insurance=100):
    motDate = None if mot is None else day(mot)
    return check_compliance(age, motDate, day(insurance), TODAY)


class checkComplianceSpecTests(unittest.TestCase):

    # Valid partition: everything in date
    def testAllInDate(self):
        self.assertEqual(check()["result"], "ok")

    # Boundary: MOT expiry yesterday, today, in 30 days, in 31 days
    def testMotBoundary(self):
        cases = [(-1, "blocked"), (0, "warning"), (1, "warning"), (30, "warning"), (31, "ok")]
        for offset, expected in cases:
            with self.subTest(offset=offset):
                self.assertEqual(check(mot=offset)["result"], expected)

    # Boundary: insurance works the same way
    def testInsuranceBoundary(self):
        cases = [(-1, "blocked"), (0, "warning"), (30, "warning"), (31, "ok")]
        for offset, expected in cases:
            with self.subTest(offset=offset):
                self.assertEqual(check(insurance=offset)["result"], expected)

    # Both expired
    def testBothExpired(self):
        result = check(mot=-10, insurance=-10)
        self.assertEqual(result["result"], "blocked")
        self.assertIn("MOT has expired.", result["reason"])
        self.assertIn("Insurance has expired.", result["reason"])

    # Expired and a warning together is still blocked, and the reason shows both
    def testExpiredAndWarning(self):
        result = check(mot=-1, insurance=10)
        self.assertEqual(result["result"], "blocked")
        self.assertIn("MOT has expired.", result["reason"])
        self.assertIn("Insurance runs out within 30 days.", result["reason"])

    # Two warnings
    def testBothWarnings(self):
        result = check(mot=5, insurance=5)
        self.assertEqual(result["result"], "warning")
        self.assertIn("MOT runs out within 30 days.", result["reason"])
        self.assertIn("Insurance runs out within 30 days.", result["reason"])

    # Boundary: under 3 years old skips the MOT check, exactly 3 does not
    def testAgeBoundary(self):
        self.assertEqual(check(age=2.99, mot=-50)["result"], "ok")
        self.assertEqual(check(age=2, mot=-50)["result"], "ok")
        self.assertEqual(check(age=0, mot=-50)["result"], "ok")
        self.assertEqual(check(age=3, mot=-50)["result"], "blocked")
        self.assertEqual(check(age=10, mot=-50)["result"], "blocked")

    # A new vehicle does not need an MOT date, but insurance is still checked
    def testNewVehicleNoMot(self):
        self.assertEqual(check(age=1, mot=None)["result"], "ok")
        self.assertEqual(check(age=1, mot=None, insurance=-5)["result"], "blocked")

    # The reason says when the MOT check was skipped, and not "MOT ... in date"
    def testMotSkippedReason(self):
        self.assertEqual(check(age=1, mot=None)["reason"],
                         "Insurance is in date. MOT check skipped because the vehicle is under 3 years old.")
        self.assertEqual(check(age=5)["reason"], "MOT and insurance are in date.")

    # An older vehicle must have an MOT date
    def testOldVehicleNeedsMot(self):
        self.assertEqual(check(age=3, mot=None)["result"], "invalid")

    # The result always comes with a reason
    def testReasonShown(self):
        for result in [check(), check(mot=5), check(mot=-5)]:
            self.assertTrue(len(result["reason"]) > 0)

    # Invalid partitions: age
    def testBadAge(self):
        for age in [-1, "5", None, True, float("nan")]:
            with self.subTest(age=age):
                self.assertEqual(check(age=age)["result"], "invalid")

    # Invalid partitions: dates
    def testBadDates(self):
        self.assertEqual(check_compliance(5, day(50), day(50), None)["result"], "invalid")
        self.assertEqual(check_compliance(5, day(50), "2027-01-01", TODAY)["result"], "invalid")
        self.assertEqual(check_compliance(5, day(50), None, TODAY)["result"], "invalid")
        self.assertEqual(check_compliance(5, "2027-01-01", day(50), TODAY)["result"], "invalid")
        self.assertEqual(check_compliance(5, day(50), datetime(2027, 1, 1, 9, 0), TODAY)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
