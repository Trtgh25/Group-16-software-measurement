# VF2 Check vehicle availability - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime, timedelta

from fleet.is_available import is_available

START = datetime(2026, 12, 20, 9, 0)


def t(minutes):
    return START + timedelta(minutes=minutes)


def slot(first, second):
    return (t(first), t(second))


def check(status="available", start=0, end=180, bookings=(), maintenance=()):
    return is_available(status, t(start), t(end), list(bookings), list(maintenance))


class isAvailableSpecTests(unittest.TestCase):

    # Valid partition: free vehicle with nothing else booked
    def testFreeVehicle(self):
        self.assertEqual(check()["result"], "available")

    # Status partitions: only available (any case or spacing) is accepted
    def testStatusPartitions(self):
        for status in ["booked", "in_maintenance", "out_of_service", "retired", "broken", None]:
            with self.subTest(status=status):
                self.assertEqual(check(status=status)["result"], "unavailable")
        self.assertEqual(check(status=" Available ")["result"], "available")

    # Boundary: end before start and end equal to start
    def testEndNotAfterStart(self):
        for end in [-60, 0]:
            with self.subTest(end=end):
                self.assertEqual(check(end=end)["result"], "invalid")

    # Boundary: 59 minutes, 1 hour, 72 hours and 72 hours 1 minute
    def testDurationBoundary(self):
        cases = [(59, "invalid"), (60, "available"),
                 (72 * 60, "available"), (72 * 60 + 1, "invalid")]
        for minutes, expected in cases:
            with self.subTest(minutes=minutes):
                self.assertEqual(check(end=minutes)["result"], expected)

    # Booking clash partitions: overlaps the start, the end, sits inside, or surrounds
    def testBookingClashPartitions(self):
        cases = [slot(-60, 60), slot(120, 300), slot(30, 90), slot(-60, 300)]
        for booking in cases:
            with self.subTest(booking=booking):
                self.assertEqual(check(bookings=[booking])["result"], "unavailable")

    # Boundary: the 1 hour cleaning gap before the trip
    def testCleaningGapBefore(self):
        self.assertEqual(check(bookings=[slot(-300, -60)])["result"], "available")
        self.assertEqual(check(bookings=[slot(-300, -59)])["result"], "unavailable")

    # Boundary: the 1 hour cleaning gap after the trip
    def testCleaningGapAfter(self):
        self.assertEqual(check(bookings=[slot(240, 400)])["result"], "available")
        self.assertEqual(check(bookings=[slot(239, 400)])["result"], "unavailable")

    # Bookings that are far away do not matter
    def testFarBookingsIgnored(self):
        far = [slot(-1000, -500), slot(1000, 1200)]
        self.assertEqual(check(bookings=far)["result"], "available")

    # Maintenance clash partitions
    def testMaintenanceClash(self):
        for slotTime in [slot(-60, 60), slot(120, 300), slot(-60, 300)]:
            with self.subTest(slotTime=slotTime):
                self.assertEqual(check(maintenance=[slotTime])["result"], "unavailable")

    # Maintenance that only touches the trip does not clash (no gap needed)
    def testMaintenanceTouching(self):
        self.assertEqual(check(maintenance=[slot(-120, 0)])["result"], "available")
        self.assertEqual(check(maintenance=[slot(180, 300)])["result"], "available")

    # Maintenance that is far away does not matter
    def testFarMaintenanceIgnored(self):
        self.assertEqual(check(maintenance=[slot(-1000, -500)])["result"], "available")

    # Invalid partitions: start or end is not a date and time
    def testBadTimes(self):
        cases = [("2026-12-20", t(60)), (t(0), None), (date(2026, 12, 20), t(60)), (None, None)]
        for start, end in cases:
            with self.subTest(start=start, end=end):
                self.assertEqual(is_available("available", start, end, [], [])["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
