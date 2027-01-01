# VF2 Check vehicle availability - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import datetime, timedelta

from fleet.is_available import is_available

START = datetime(2026, 12, 20, 9, 0)


def t(minutes):
    return START + timedelta(minutes=minutes)


class isAvailableBranchTests(unittest.TestCase):

    def result(self, status="available", start=t(0), end=t(180), bookings=(), maintenance=()):
        return is_available(status, start, end, list(bookings), list(maintenance))

    # Branch 1 true via the start operand: start is not a date and time
    def testStartNotDateTime(self):
        self.assertEqual(self.result(start="9am")["reason"],
                         "Start and end must be real dates and times.")

    # Branch 1 true via the end operand: end is not a date and time
    def testEndNotDateTime(self):
        self.assertEqual(self.result(end=None)["reason"],
                         "Start and end must be real dates and times.")

    # Branch 2 true: end is not after start
    def testEndNotAfterStart(self):
        self.assertEqual(self.result(end=t(0))["reason"], "End time must be after start time.")

    # Branch 3 true via the under 1 hour operand
    def testTooShort(self):
        self.assertEqual(self.result(end=t(30))["reason"],
                         "Booking must be between 1 and 72 hours.")

    # Branch 3 true via the over 72 hours operand
    def testTooLong(self):
        self.assertEqual(self.result(end=t(73 * 60))["reason"],
                         "Booking must be between 1 and 72 hours.")

    # Branch 4 true: status is not available
    def testStatusNotAvailable(self):
        self.assertEqual(self.result(status="retired")["reason"],
                         "Vehicle status must be available.")

    # Booking loop: empty list means the loop is skipped
    def testNoBookings(self):
        self.assertEqual(self.result(bookings=[])["result"], "available")

    # Booking if false: first operand false (booking ends over an hour before the trip)
    def testBookingMuchEarlier(self):
        self.assertEqual(self.result(bookings=[(t(-600), t(-300))])["result"], "available")

    # Booking if false: first operand true, second false (booking starts over an hour after)
    def testBookingMuchLater(self):
        self.assertEqual(self.result(bookings=[(t(600), t(700))])["result"], "available")

    # Booking if true: both operands true
    def testBookingClash(self):
        self.assertEqual(self.result(bookings=[(t(120), t(300))])["reason"],
                         "Clashes with another booking (1 hour cleaning gap).")

    # Maintenance loop: empty list means the loop is skipped
    def testNoMaintenance(self):
        self.assertEqual(self.result(maintenance=[])["result"], "available")

    # Maintenance if false: first operand false (slot ended before the trip)
    def testMaintenanceEarlier(self):
        self.assertEqual(self.result(maintenance=[(t(-600), t(-300))])["result"], "available")

    # Maintenance if false: first operand true, second false (slot starts after the trip)
    def testMaintenanceLater(self):
        self.assertEqual(self.result(maintenance=[(t(600), t(700))])["result"], "available")

    # Maintenance if true: both operands true
    def testMaintenanceClash(self):
        self.assertEqual(self.result(maintenance=[(t(60), t(120))])["reason"],
                         "Clashes with scheduled maintenance.")

    # All branches false: the vehicle is free
    def testFree(self):
        self.assertEqual(self.result()["result"], "available")


if __name__ == "__main__":
    unittest.main()
