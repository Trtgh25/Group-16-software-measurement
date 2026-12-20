# VF4 Schedule maintenance - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest
from datetime import date, datetime, timedelta

from fleet.schedule_maintenance import schedule_maintenance

TODAY = date(2026, 12, 21)


def day(n):
    return TODAY + timedelta(days=n)


def book(when=3, kind="service", hours=4, clash=False, others=1):
    return schedule_maintenance(day(when), kind, hours, TODAY, clash, others)


class scheduleMaintenanceConcolicTests(unittest.TestCase):

    # C01 seed: service in 3 days, 4 hours, no clash, 1 vehicle already
    # Path: dates ok, D >= T, kind ok, 1 <= H <= 48, V is a good int,
    # not (C and not U), V < 2
    def testC01Seed(self):
        self.assertEqual(book()["result"], "scheduled")

    # C02 flip "V < 2" -> V = 2
    def testC02FlipVehicles(self):
        self.assertEqual(book(others=2)["result"], "rejected")

    # C03 flip "not (C and not U)" -> C = True
    def testC03FlipClash(self):
        self.assertEqual(book(clash=True)["result"], "rejected")

    # C04 from C03 flip "not U" -> make it urgent: repair today
    def testC04FlipUrgent(self):
        self.assertEqual(book(when=0, kind="repair", clash=True)["result"], "scheduled")

    # C05 from C04 flip "D = T" -> repair but tomorrow
    def testC05FlipUrgentDate(self):
        self.assertEqual(book(when=1, kind="repair", clash=True)["result"], "rejected")

    # C06 flip "V >= 0" -> V = -1
    def testC06FlipNegativeCount(self):
        self.assertEqual(book(others=-1)["result"], "invalid")

    # C07 flip "V is an int" -> V = text
    def testC07FlipCountType(self):
        self.assertEqual(book(others="1")["result"], "invalid")

    # C08 flip "H <= 48" -> H = 49
    def testC08FlipHighHours(self):
        self.assertEqual(book(hours=49)["result"], "invalid")

    # C09 flip "H >= 1" -> H = 0.5
    def testC09FlipLowHours(self):
        self.assertEqual(book(hours=0.5)["result"], "invalid")

    # C10 flip "H is a number" -> H = text
    def testC10FlipHoursType(self):
        self.assertEqual(book(hours="4")["result"], "invalid")

    # C11 flip "K is valid" -> K = paint
    def testC11FlipKind(self):
        self.assertEqual(book(kind="paint")["result"], "invalid")

    # C12 flip "D >= T" -> D = yesterday
    def testC12FlipPast(self):
        self.assertEqual(book(when=-1)["result"], "invalid")

    # C13 flip "D is a date" -> D = a date and time
    def testC13FlipDateType(self):
        result = schedule_maintenance(datetime(2026, 12, 24, 9, 0), "service", 4, TODAY, False, 1)
        self.assertEqual(result["result"], "invalid")

    # C14 flip "T is a date" -> T = text
    def testC14FlipTodayType(self):
        self.assertEqual(
            schedule_maintenance(day(3), "service", 4, "today", False, 1)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
