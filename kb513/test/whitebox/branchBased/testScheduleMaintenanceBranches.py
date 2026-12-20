# VF4 Schedule maintenance - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, timedelta

from fleet.schedule_maintenance import schedule_maintenance

TODAY = date(2026, 12, 21)


def day(n):
    return TODAY + timedelta(days=n)


def book(when=3, kind="service", hours=4, clash=False, others=0):
    return schedule_maintenance(day(when), kind, hours, TODAY, clash, others)


class scheduleMaintenanceBranchTests(unittest.TestCase):

    # Branch 1 true via the first operand: date is not a date
    def testDateNotDate(self):
        result = schedule_maintenance("soon", "service", 4, TODAY, False, 0)
        self.assertEqual(result["reason"], "Date and today must be real dates.")

    # Branch 1 true via the second operand: today is not a date
    def testTodayNotDate(self):
        result = schedule_maintenance(day(3), "service", 4, None, False, 0)
        self.assertEqual(result["reason"], "Date and today must be real dates.")

    # Branch 2 true: date in the past
    def testPastDate(self):
        self.assertEqual(book(when=-2)["reason"], "Maintenance date cannot be in the past.")

    # Branch 3 true: unknown kind
    def testBadKind(self):
        self.assertEqual(book(kind="paint")["reason"],
                         "Kind must be service, repair or inspection.")

    # Branch 4 true via the first operand: hours is not a number
    def testHoursNotNumber(self):
        self.assertEqual(book(hours="4")["reason"], "Duration must be between 1 and 48 hours.")

    # Branch 4 true via the second operand: number but out of range
    def testHoursOutOfRange(self):
        self.assertEqual(book(hours=60)["reason"], "Duration must be between 1 and 48 hours.")

    # Branch 5 true via the first operand: count is not a whole number
    def testCountNotInt(self):
        self.assertEqual(book(others="1")["result"], "invalid")

    # Branch 5 true via the second operand: count is negative
    def testCountNegative(self):
        self.assertEqual(book(others=-1)["result"], "invalid")

    # urgentRepair false because kind is not repair
    # Branch 6 true: clash and not urgent
    def testClashNotUrgent(self):
        self.assertEqual(book(clash=True)["reason"],
                         "Clashes with a booking and it is not an urgent repair.")

    # urgentRepair false because date is not today (first operand true, second false)
    def testRepairLater(self):
        self.assertEqual(book(when=4, kind="repair", clash=True)["result"], "rejected")

    # Branch 6 false because the repair is urgent (clash true, urgent true)
    def testUrgentRepair(self):
        self.assertEqual(book(when=0, kind="repair", clash=True)["result"], "scheduled")

    # Branch 6 false because there is no clash
    def testNoClash(self):
        self.assertEqual(book(clash=False)["result"], "scheduled")

    # Branch 7 true: 2 vehicles already in maintenance
    def testDayFull(self):
        self.assertEqual(book(others=2)["reason"], "Already 2 vehicles in maintenance that day.")

    # Branch 7 false: all good
    def testBooked(self):
        self.assertEqual(book(others=1)["reason"], "Maintenance booked.")


if __name__ == "__main__":
    unittest.main()
