# VF2 Check vehicle availability - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest
from datetime import datetime, timedelta

from fleet.is_available import is_available

START = datetime(2026, 12, 20, 9, 0)


def t(minutes):
    return START + timedelta(minutes=minutes)


class isAvailableConcolicTests(unittest.TestCase):

    def result(self, status="available", start=t(0), end=t(180),
               bookings=((t(-900), t(-600)),), maintenance=((t(-900), t(-600)),)):
        return is_available(status, start, end, list(bookings), list(maintenance))

    # C01 seed: 3 hour trip, status available, one early booking, one early slot
    # Path: both are date and times, E > S, 1 <= H <= 72, status available,
    # booking ended more than 1 hour before S, slot ended before S
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "available")

    # C02 flip "slot ends before S" -> slot overlaps the trip
    def testC02FlipMaintenance(self):
        self.assertEqual(self.result(maintenance=[(t(60), t(120))])["result"], "unavailable")

    # C03 from the seed make the slot start after the trip (first operand true, second false)
    def testC03MaintenanceAfter(self):
        self.assertEqual(self.result(maintenance=[(t(400), t(500))])["result"], "available")

    # C04 from C03 flip "slot starts after E" -> slot starts during the trip
    def testC04FlipMaintenanceStart(self):
        self.assertEqual(self.result(maintenance=[(t(170), t(500))])["result"], "unavailable")

    # C05 flip "booking ended over 1 hour before S" -> booking ends 30 minutes before
    def testC05FlipBooking(self):
        self.assertEqual(self.result(bookings=[(t(-300), t(-30))])["result"], "unavailable")

    # C06 make the booking start after the trip (first operand true, second false)
    def testC06BookingAfter(self):
        self.assertEqual(self.result(bookings=[(t(400), t(500))])["result"], "available")

    # C07 from C06 flip "booking starts over 1 hour after E" -> starts 30 minutes after E
    def testC07FlipBookingStart(self):
        self.assertEqual(self.result(bookings=[(t(210), t(500))])["result"], "unavailable")

    # C08 flip "status is available" -> status = booked
    def testC08FlipStatus(self):
        self.assertEqual(self.result(status="booked")["result"], "unavailable")

    # C09 flip "H <= 72" -> trip of 73 hours
    def testC09FlipUpperHours(self):
        self.assertEqual(self.result(end=t(73 * 60))["result"], "invalid")

    # C10 flip "H >= 1" -> trip of 30 minutes
    def testC10FlipLowerHours(self):
        self.assertEqual(self.result(end=t(30))["result"], "invalid")

    # C11 flip "E > S" -> E = S
    def testC11FlipEnd(self):
        self.assertEqual(self.result(end=t(0))["result"], "invalid")

    # C12 flip "E is a date and time" -> E = None
    def testC12FlipEndType(self):
        self.assertEqual(self.result(end=None)["result"], "invalid")

    # C13 flip "S is a date and time" -> S = text
    def testC13FlipStartType(self):
        self.assertEqual(self.result(start="9am")["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
