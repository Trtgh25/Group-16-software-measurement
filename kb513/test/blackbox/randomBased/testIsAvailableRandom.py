# VF2 Check vehicle availability - random-based testing
# Random trips, bookings and maintenance slots with a fixed seed so runs repeat

import random
import unittest
from datetime import datetime, timedelta

from fleet.is_available import is_available

START = datetime(2026, 12, 20, 9, 0)


def t(minutes):
    return START + timedelta(minutes=minutes)


class isAvailableRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def trip(self):
        start = self.rng.randint(0, 10000)
        return start, start + self.rng.randint(60, 72 * 60)

    def farSlots(self, start, end, gap):
        slots = []
        for _ in range(self.rng.randint(0, 3)):
            length = self.rng.randint(1, 600)
            if self.rng.random() < 0.5:
                last = start - gap - self.rng.randint(0, 2000)
                slots.append((t(last - length), t(last)))
            else:
                first = end + gap + self.rng.randint(0, 2000)
                slots.append((t(first), t(first + length)))
        return slots

    def testRandomFreeVehicles(self):
        for sample in range(60):
            start, end = self.trip()
            bookings = self.farSlots(start, end, 60)
            maintenance = self.farSlots(start, end, 0)
            with self.subTest(sample=sample):
                result = is_available("available", t(start), t(end), bookings, maintenance)
                self.assertEqual(result["result"], "available")

    def testRandomBookingClashes(self):
        for sample in range(40):
            start, end = self.trip()
            bookingStart = end + 60 - self.rng.randint(1, 600)
            bookingEnd = max(bookingStart + 1, start - 60 + self.rng.randint(1, 600))
            with self.subTest(sample=sample):
                result = is_available("available", t(start), t(end),
                                      [(t(bookingStart), t(bookingEnd))], [])
                self.assertEqual(result["result"], "unavailable")

    def testRandomMaintenanceClashes(self):
        for sample in range(40):
            start, end = self.trip()
            slotStart = end - self.rng.randint(1, 600)
            slotEnd = max(slotStart + 1, start + self.rng.randint(1, 600))
            with self.subTest(sample=sample):
                result = is_available("available", t(start), t(end), [],
                                      [(t(slotStart), t(slotEnd))])
                self.assertEqual(result["result"], "unavailable")

    def testRandomBadDurations(self):
        for sample in range(40):
            start = self.rng.randint(0, 10000)
            minutes = self.rng.choice([self.rng.randint(1, 59),
                                       self.rng.randint(72 * 60 + 1, 20000),
                                       -self.rng.randint(0, 3000)])
            with self.subTest(minutes=minutes):
                result = is_available("available", t(start), t(start + minutes), [], [])
                self.assertEqual(result["result"], "invalid")

    def testRandomBadStatus(self):
        for sample in range(30):
            start, end = self.trip()
            status = self.rng.choice(["booked", "in_maintenance", "out_of_service",
                                      "retired", "", None, "unknown"])
            with self.subTest(status=status):
                self.assertEqual(
                    is_available(status, t(start), t(end), [], [])["result"], "unavailable")

    def testRandomBadTimes(self):
        for sample in range(30):
            bad = self.rng.choice([None, "2026-12-20 09:00", 12345, 9.5, [t(0)]])
            if self.rng.random() < 0.5:
                result = is_available("available", bad, t(600), [], [])
            else:
                result = is_available("available", t(0), bad, [], [])
            with self.subTest(bad=bad):
                self.assertEqual(result["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
