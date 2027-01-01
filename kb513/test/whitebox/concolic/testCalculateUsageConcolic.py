# VF10 Fleet usage report - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.calculate_usage import calculate_usage


def usage(status="available", booked=50, period=100, maintenance=0, days=30):
    return calculate_usage(status, booked, period, maintenance, days)["result"]


class calculateUsageConcolicTests(unittest.TestCase):

    # C01 seed: available, 50 of 100 hours booked, 0 hours in maintenance
    # Path: not retired, P is a good number and P > 0, B ok and B <= P, M ok and M <= P,
    # B * 100 >= 20 * P and B * 100 <= 80 * P
    def testC01Seed(self):
        self.assertEqual(usage(), "normal")

    # C02 flip "B * 100 >= 20 * P" -> B = 10
    def testC02FlipUnderused(self):
        self.assertEqual(usage(booked=10), "underused")

    # C03 flip "B * 100 <= 80 * P" -> B = 90
    def testC03FlipOverused(self):
        self.assertEqual(usage(booked=90), "overused")

    # C04 flip "M <= P" -> M = 150
    def testC04FlipMaintenanceTooMany(self):
        self.assertEqual(usage(maintenance=150), "invalid")

    # C05 flip "M is a good number" -> M = -1
    def testC05FlipMaintenanceNumber(self):
        self.assertEqual(usage(maintenance=-1), "invalid")

    # C06 flip "B <= P" -> B = 150
    def testC06FlipBookedTooMany(self):
        self.assertEqual(usage(booked=150), "invalid")

    # C07 flip "B is a good number" -> B = text
    def testC07FlipBookedNumber(self):
        self.assertEqual(usage(booked="50"), "invalid")

    # C08 flip "P > 0" -> P = 0
    def testC08FlipPeriodZero(self):
        self.assertEqual(usage(period=0), "invalid")

    # C09 flip "P is a good number" -> P = None
    def testC09FlipPeriodNumber(self):
        self.assertEqual(usage(period=None), "invalid")

    # C10 flip "S is not retired" -> retired
    def testC10FlipRetired(self):
        self.assertEqual(usage(status="retired"), "skipped")

    # C11 flip "B * 100 >= 20 * P" from the seed, solved exactly at the limit with decimals:
    # B * 100 = 20 * 11.3 = 226 -> B = 2.26 stays normal, so the flip needs B = 2.25
    def testC11DecimalLowerEdge(self):
        self.assertEqual(usage(booked=2.26, period=11.3), "normal")
        self.assertEqual(usage(booked=2.25, period=11.3), "underused")

    # C12 flip "B * 100 <= 80 * P" at the exact limit with decimals: B = 9.04 is normal, B = 9.05 flips it
    def testC12DecimalUpperEdge(self):
        self.assertEqual(usage(booked=9.04, period=11.3), "normal")
        self.assertEqual(usage(booked=9.05, period=11.3), "overused")

    # C13 flip "P is a good number" again, with the infinite case
    def testC13FlipPeriodInfinite(self):
        self.assertEqual(usage(period=float("inf")), "invalid")


if __name__ == "__main__":
    unittest.main()
