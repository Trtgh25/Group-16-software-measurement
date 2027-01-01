# VF8 Check MOT and insurance - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest
from datetime import date, timedelta

from fleet.check_compliance import check_compliance

TODAY = date(2026, 12, 26)


def day(n):
    return TODAY + timedelta(days=n)


def check(age=5, mot=day(100), insurance=day(100), today=TODAY):
    return check_compliance(age, mot, insurance, today)["result"]


class checkComplianceConcolicTests(unittest.TestCase):

    # C01 seed: 5 year old vehicle, MOT and insurance both 100 days away
    # Path: dates ok, A ok, A >= 3, M is a date, m >= 0 and m > 30, i >= 0 and i > 30
    def testC01Seed(self):
        self.assertEqual(check(), "ok")

    # C02 flip "i > 30" -> i = 10
    def testC02FlipInsuranceSoon(self):
        self.assertEqual(check(insurance=day(10)), "warning")

    # C03 from C02 flip "i >= 0" -> i = -1
    def testC03FlipInsuranceExpired(self):
        self.assertEqual(check(insurance=day(-1)), "blocked")

    # C04 flip "m > 30" -> m = 10
    def testC04FlipMotSoon(self):
        self.assertEqual(check(mot=day(10)), "warning")

    # C05 from C04 flip "m >= 0" -> m = -1
    def testC05FlipMotExpired(self):
        self.assertEqual(check(mot=day(-1)), "blocked")

    # C06 from C05 flip "A >= 3" -> A = 2, so the expired MOT is skipped
    def testC06FlipAge(self):
        self.assertEqual(check(age=2, mot=day(-1)), "ok")

    # C12 from C01 flip "A >= 3" -> A = 2 with fine insurance: the MOT check is skipped and the reason says so
    def testC12FlipAgeReason(self):
        self.assertEqual(check_compliance(2, None, day(100), TODAY)["reason"],
                         "Insurance is in date. MOT check skipped because the vehicle is under 3 years old.")

    # C07 flip "M is a date" -> M = None
    def testC07FlipMotType(self):
        self.assertEqual(check(mot=None), "invalid")

    # C08 flip "A >= 0" -> A = -1
    def testC08FlipAgeNegative(self):
        self.assertEqual(check(age=-1), "invalid")

    # C09 flip "A is a number" -> text
    def testC09FlipAgeType(self):
        self.assertEqual(check(age="5"), "invalid")

    # C10 flip "I is a date" -> I = text
    def testC10FlipInsuranceType(self):
        self.assertEqual(check(insurance="soon"), "invalid")

    # C11 flip "T is a date" -> T = None
    def testC11FlipTodayType(self):
        self.assertEqual(check(today=None), "invalid")


if __name__ == "__main__":
    unittest.main()
