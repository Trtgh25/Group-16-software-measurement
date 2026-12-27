# VF5 Check if maintenance is due - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest
from datetime import date, timedelta

from fleet.maintenance_due import maintenance_due

TODAY = date(2026, 12, 21)


def ago(days):
    return TODAY - timedelta(days=days)


def check(vehicle="car", fuel="petrol", miles=5000, last=None, today=TODAY):
    if last is None:
        last = ago(30)
    return maintenance_due(vehicle, fuel, miles, last, today)["result"]


class maintenanceDueConcolicTests(unittest.TestCase):

    # C01 seed: petrol car, 5,000 miles, serviced 30 days ago
    # Path: V is car, M ok, dates ok, F not electric, O < -500, Q < -14
    def testC01Seed(self):
        self.assertEqual(check(), "OK")

    # C02 flip "O < -500" -> O = -200
    def testC02FlipDueSoonMiles(self):
        self.assertEqual(check(miles=9800), "due soon")

    # C03 from C02 flip "O <= 0" -> O = 500
    def testC03FlipOverdueMiles(self):
        self.assertEqual(check(miles=10500), "overdue")

    # C04 from C03 flip "O <= 2000" -> O = 3000
    def testC04FlipCriticalMiles(self):
        self.assertEqual(check(miles=13000), "critical")

    # C05 flip "Q < -14" -> Q = -5
    def testC05FlipDueSoonTime(self):
        self.assertEqual(check(last=ago(360)), "due soon")

    # C06 from C05 flip "Q <= 0" -> Q = 35
    def testC06FlipOverdueTime(self):
        self.assertEqual(check(last=ago(400)), "overdue")

    # C07 from C02 flip "F is not electric" -> electric with the same miles
    def testC07FlipElectric(self):
        self.assertEqual(check(fuel="electric", miles=9800), "OK")

    # C08 flip "L <= T" -> L in the future
    def testC08FlipFutureService(self):
        self.assertEqual(check(last=ago(-1)), "invalid")

    # C09 flip "T is a date" -> T = None
    def testC09FlipTodayType(self):
        self.assertEqual(check(today=None), "invalid")

    # C10 flip "L is a date" -> L = text
    def testC10FlipLastType(self):
        self.assertEqual(check(last="last week"), "invalid")

    # C11 flip "M >= 0" -> M = -1
    def testC11FlipNegativeMiles(self):
        self.assertEqual(check(miles=-1), "invalid")

    # C12 flip "M is a number" -> M = text
    def testC12FlipMilesType(self):
        self.assertEqual(check(miles="5000"), "invalid")

    # C13 flip "V is car, van or minibus" -> V = bike
    def testC13FlipVehicle(self):
        self.assertEqual(check(vehicle="bike"), "invalid")

    # C15 from the seed use a minibus (the third value of V)
    def testC15Minibus(self):
        self.assertEqual(check(vehicle="minibus", miles=7700), "overdue")

    # C14 from the seed use a van (the other value of V)
    def testC14Van(self):
        self.assertEqual(check(vehicle="van", miles=7700), "overdue")


if __name__ == "__main__":
    unittest.main()
