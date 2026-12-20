# VF4 Schedule maintenance - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime, timedelta

from fleet.schedule_maintenance import schedule_maintenance

TODAY = date(2026, 12, 21)


def day(n):
    return TODAY + timedelta(days=n)


def book(when=3, kind="service", hours=4, clash=False, others=0):
    return schedule_maintenance(day(when), kind, hours, TODAY, clash, others)


class scheduleMaintenanceSpecTests(unittest.TestCase):

    # Valid partition: a normal booking in the future
    def testNormalBooking(self):
        self.assertEqual(book()["result"], "scheduled")

    # Boundary: yesterday is in the past, today and tomorrow are fine
    def testDateBoundary(self):
        self.assertEqual(book(when=-1)["result"], "invalid")
        self.assertEqual(book(when=0)["result"], "scheduled")
        self.assertEqual(book(when=1)["result"], "scheduled")

    # Invalid partitions: date is not a real date
    def testBadDates(self):
        for bad in ["2026-12-25", None, 20261225, datetime(2026, 12, 25, 9, 0)]:
            with self.subTest(bad=bad):
                result = schedule_maintenance(bad, "service", 4, TODAY, False, 0)
                self.assertEqual(result["result"], "invalid")

    # Invalid partition: today is not a real date
    def testBadToday(self):
        self.assertEqual(
            schedule_maintenance(day(3), "service", 4, "today", False, 0)["result"], "invalid")

    # Valid partitions: the three kinds, with capitals and spaces
    def testKinds(self):
        for kind in ["service", "repair", "inspection", " Service ", "INSPECTION"]:
            with self.subTest(kind=kind):
                self.assertEqual(book(kind=kind)["result"], "scheduled")

    # Invalid partitions: anything else
    def testBadKinds(self):
        for kind in ["paint", "wash", "", None, 5]:
            with self.subTest(kind=kind):
                self.assertEqual(book(kind=kind)["result"], "invalid")

    # Boundary: 1 to 48 hours
    def testHoursBoundary(self):
        cases = [(0.5, "invalid"), (0.99, "invalid"), (1, "scheduled"), (1.5, "scheduled"),
                 (48, "scheduled"), (48.01, "invalid"), (49, "invalid"), (-3, "invalid")]
        for hours, expected in cases:
            with self.subTest(hours=hours):
                self.assertEqual(book(hours=hours)["result"], expected)

    # Invalid partitions: hours not a number
    def testBadHours(self):
        for hours in ["4", None, True, [4]]:
            with self.subTest(hours=hours):
                self.assertEqual(book(hours=hours)["result"], "invalid")

    # A booking clash is rejected for service and inspection
    def testClashRejected(self):
        for kind in ["service", "inspection"]:
            with self.subTest(kind=kind):
                self.assertEqual(book(kind=kind, clash=True)["result"], "rejected")

    # An urgent repair (repair needed today) may clash with a booking
    def testUrgentRepairAllowed(self):
        self.assertEqual(book(when=0, kind="repair", clash=True)["result"], "scheduled")

    # A repair that is not today is not urgent
    def testRepairNotToday(self):
        self.assertEqual(book(when=2, kind="repair", clash=True)["result"], "rejected")

    # Today but not a repair is not urgent
    def testInspectionToday(self):
        self.assertEqual(book(when=0, kind="inspection", clash=True)["result"], "rejected")

    # Boundary: max 2 vehicles in maintenance on the same day
    def testVehiclesBoundary(self):
        cases = [(0, "scheduled"), (1, "scheduled"), (2, "rejected"), (3, "rejected")]
        for others, expected in cases:
            with self.subTest(others=others):
                self.assertEqual(book(others=others)["result"], expected)

    # The limit of 2 also applies to an urgent repair
    def testUrgentRepairStillLimited(self):
        self.assertEqual(book(when=0, kind="repair", clash=True, others=2)["result"], "rejected")

    # Invalid partitions: number of vehicles
    def testBadVehicleCount(self):
        for others in [-1, 1.5, "1", None, True]:
            with self.subTest(others=others):
                self.assertEqual(book(others=others)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
