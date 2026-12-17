# VF2 Check vehicle availability - symbolic execution testing
# Symbolic inputs: A status, S start, E end, B list of bookings (bs, be),
# M list of maintenance slots (ms, me). H is the length of the trip in hours and
# G is the 1 hour cleaning gap. Each test covers one feasible path through the
# symbolic execution tree, with its path condition above it.

import unittest
from datetime import datetime, timedelta

from fleet.is_available import is_available

START = datetime(2026, 12, 20, 9, 0)


def t(minutes):
    return START + timedelta(minutes=minutes)


class isAvailableSymbolicTests(unittest.TestCase):

    def result(self, status="available", start=t(0), end=t(180), bookings=(), maintenance=()):
        return is_available(status, start, end, list(bookings), list(maintenance))

    # Path 1: S is not exactly a date and time OR E is not exactly a date and time
    def testP1BadTypes(self):
        self.assertEqual(self.result(start="now")["result"], "invalid")
        self.assertEqual(self.result(end=5)["result"], "invalid")

    # Path 2: S and E valid AND E <= S
    def testP2EndNotAfterStart(self):
        self.assertEqual(self.result(end=t(0))["result"], "invalid")
        self.assertEqual(self.result(end=t(-10))["result"], "invalid")

    # Path 3: E > S AND (H < 1 OR H > 72)
    def testP3BadDuration(self):
        self.assertEqual(self.result(end=t(10))["result"], "invalid")
        self.assertEqual(self.result(end=t(80 * 60))["result"], "invalid")

    # Path 4: 1 <= H <= 72 AND tidy(A) != available
    def testP4StatusNotAvailable(self):
        self.assertEqual(self.result(status="booked")["result"], "unavailable")
        self.assertEqual(self.result(status=None)["result"], "unavailable")

    # Path 5: tidy(A) = available AND some booking has S < be + G AND E + G > bs
    def testP5BookingClash(self):
        far = (t(-900), t(-600))
        clash = (t(150), t(400))
        self.assertIn("booking", self.result(bookings=[far, clash])["reason"])

    # Path 6: no booking clashes AND some maintenance slot has S < me AND E > ms
    def testP6MaintenanceClash(self):
        far = (t(-900), t(-600))
        clash = (t(90), t(150))
        self.assertIn("maintenance",
                      self.result(bookings=[far], maintenance=[far, clash])["reason"])

    # Path 7: no booking clashes AND no maintenance slot clashes
    def testP7Free(self):
        farEarly = (t(-900), t(-600))
        farLate = (t(900), t(1200))
        result = self.result(bookings=[farEarly, farLate], maintenance=[farEarly, farLate])
        self.assertEqual(result["result"], "available")

    # Path 7 with empty lists (both loops are skipped)
    def testP7FreeNoLists(self):
        self.assertEqual(self.result()["result"], "available")


if __name__ == "__main__":
    unittest.main()
