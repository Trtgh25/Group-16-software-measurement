# VF10 Fleet usage report - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.calculate_usage import calculate_usage


def usage(status="available", booked=50, period=100, maintenance=0, days=30):
    return calculate_usage(status, booked, period, maintenance, days)


class calculateUsageBranchTests(unittest.TestCase):

    # Branch 1 true: retired
    def testRetired(self):
        self.assertEqual(usage(status="retired")["reason"], "Retired vehicles are skipped.")

    # Branch 2 true via the first operand: period is not a number
    def testPeriodNotNumber(self):
        self.assertEqual(usage(period="100")["reason"], "Period hours must be above 0.")

    # Branch 2 true via the second operand: period is 0
    def testPeriodZero(self):
        self.assertEqual(usage(period=0)["result"], "invalid")

    # Branch 3 true via the first operand: booked hours is not a number
    def testBookedNotNumber(self):
        self.assertEqual(usage(booked=None)["reason"],
                         "Booked hours cannot be negative or more than the period.")

    # Branch 3 true via the second operand: booked is more than the period
    def testBookedTooMany(self):
        self.assertEqual(usage(booked=150)["result"], "invalid")

    # Branch 4 true via the first operand: maintenance is not a number
    def testMaintenanceNotNumber(self):
        self.assertEqual(usage(maintenance="a lot")["reason"],
                         "Maintenance hours cannot be negative or more than the period.")

    # Branch 4 true via the second operand: maintenance is more than the period
    def testMaintenanceTooMany(self):
        self.assertEqual(usage(maintenance=150)["result"], "invalid")

    # Level branches: under 20, over 80, otherwise normal
    def testUnderused(self):
        self.assertEqual(usage(booked=10)["result"], "underused")

    def testOverused(self):
        self.assertEqual(usage(booked=90)["result"], "overused")

    def testNormal(self):
        self.assertEqual(usage(booked=40)["result"], "normal")

    # Maintenance flag true and false (a value, not a branch, but both are checked)
    def testMaintenanceFlag(self):
        self.assertEqual(usage(maintenance=40)["maintenance_flag"], True)
        self.assertEqual(usage(maintenance=10)["maintenance_flag"], False)

    # Branch 2 true via the third operand of the helper: period is infinite
    def testPeriodInfinite(self):
        self.assertEqual(usage(period=float("inf"))["result"], "invalid")

    # Decimal hours on the limits use the same branches as whole hours
    def testDecimalLevels(self):
        self.assertEqual(usage(booked=2.26, period=11.3)["result"], "normal")
        self.assertEqual(usage(booked=9.04, period=11.3)["result"], "normal")
        self.assertEqual(usage(booked=2.25, period=11.3)["result"], "underused")
        self.assertEqual(usage(booked=9.05, period=11.3)["result"], "overused")

    # The reason shows the percentage
    def testReason(self):
        self.assertEqual(usage(booked=40)["reason"], "Booked 40.0% of the period.")


if __name__ == "__main__":
    unittest.main()
