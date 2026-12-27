# VF5 Check if maintenance is due - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, timedelta

from fleet.maintenance_due import maintenance_due

TODAY = date(2026, 12, 21)


def ago(days):
    return TODAY - timedelta(days=days)


def check(vehicle="car", fuel="petrol", miles=1000, last=None, today=TODAY):
    if last is None:
        last = ago(30)
    return maintenance_due(vehicle, fuel, miles, last, today)


class maintenanceDueBranchTests(unittest.TestCase):

    # Branch 1 true: vehicle type is not car, van or minibus
    def testBadVehicle(self):
        self.assertEqual(check(vehicle="bike")["reason"], "Vehicle type must be car, van or minibus.")

    # Branch 2 true via the first operand: miles is not a number
    def testMilesNotNumber(self):
        self.assertEqual(check(miles="1000")["reason"], "Miles since service must be 0 or more.")

    # Branch 2 true via the second operand: miles is negative
    def testMilesNegative(self):
        self.assertEqual(check(miles=-5)["result"], "invalid")

    # Branch 3 true via the first operand: last service is not a date
    def testLastNotDate(self):
        self.assertEqual(check(last="yesterday")["result"], "invalid")

    # Branch 3 true via the second operand: today is not a date
    def testTodayNotDate(self):
        self.assertEqual(check(today=None)["result"], "invalid")

    # Branch 3 true via the third operand: last service is in the future
    def testLastInFuture(self):
        self.assertEqual(check(last=ago(-3))["result"], "invalid")

    # A minibus is accepted and uses the van interval
    def testMinibus(self):
        self.assertEqual(check(vehicle="minibus", miles=7501)["result"], "overdue")

    # Electric branch true and false
    def testElectricLongerInterval(self):
        self.assertEqual(check(fuel="electric", miles=11000)["result"], "OK")
        self.assertEqual(check(fuel="petrol", miles=11000)["result"], "overdue")

    # Mileage branches: critical, overdue, due soon, OK
    def testMileageCritical(self):
        self.assertEqual(check(miles=13000)["result"], "critical")

    def testMileageOverdue(self):
        self.assertEqual(check(miles=11000)["result"], "overdue")

    def testMileageDueSoon(self):
        self.assertEqual(check(miles=9700)["result"], "due soon")

    def testMileageOk(self):
        self.assertEqual(check(miles=2000)["result"], "OK")

    # Time branches: overdue, due soon, OK
    def testTimeOverdue(self):
        self.assertEqual(check(last=ago(400))["reason"],
                         "Mileage says OK, time says overdue.")

    def testTimeDueSoon(self):
        self.assertEqual(check(last=ago(360))["reason"],
                         "Mileage says OK, time says due soon.")

    def testTimeOk(self):
        self.assertEqual(check(last=ago(100))["reason"], "Mileage says OK, time says OK.")


if __name__ == "__main__":
    unittest.main()
