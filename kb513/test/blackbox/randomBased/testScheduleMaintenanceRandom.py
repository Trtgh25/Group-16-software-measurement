# VF4 Schedule maintenance - random-based testing
# Random bookings with a fixed seed so every run is the same

import random
import unittest
from datetime import date, timedelta

from fleet.schedule_maintenance import schedule_maintenance

TODAY = date(2026, 12, 21)
KINDS = ["service", "repair", "inspection"]


def day(n):
    return TODAY + timedelta(days=n)


class scheduleMaintenanceRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def hours(self):
        return round(self.rng.uniform(1, 48), 1)

    def testRandomGoodBookings(self):
        for sample in range(80):
            kind = self.rng.choice(KINDS)
            when = self.rng.randint(0, 60)
            with self.subTest(sample=sample):
                result = schedule_maintenance(day(when), kind, self.hours(), TODAY,
                                              False, self.rng.randint(0, 1))
                self.assertEqual(result["result"], "scheduled")

    def testRandomClashes(self):
        for sample in range(60):
            kind = self.rng.choice(["service", "inspection", "repair"])
            when = self.rng.randint(1, 60) if kind == "repair" else self.rng.randint(0, 60)
            with self.subTest(sample=sample):
                result = schedule_maintenance(day(when), kind, self.hours(), TODAY, True, 0)
                self.assertEqual(result["result"], "rejected")

    def testRandomUrgentRepairs(self):
        for sample in range(30):
            with self.subTest(sample=sample):
                result = schedule_maintenance(day(0), "repair", self.hours(), TODAY, True,
                                              self.rng.randint(0, 1))
                self.assertEqual(result["result"], "scheduled")

    def testRandomFullDays(self):
        for sample in range(40):
            with self.subTest(sample=sample):
                result = schedule_maintenance(day(self.rng.randint(0, 60)),
                                              self.rng.choice(KINDS), self.hours(), TODAY,
                                              False, self.rng.randint(2, 8))
                self.assertEqual(result["result"], "rejected")

    def testRandomPastDates(self):
        for sample in range(40):
            with self.subTest(sample=sample):
                result = schedule_maintenance(day(-self.rng.randint(1, 400)),
                                              self.rng.choice(KINDS), self.hours(), TODAY,
                                              False, 0)
                self.assertEqual(result["result"], "invalid")

    def testRandomBadKinds(self):
        for sample in range(30):
            kind = self.rng.choice(["paint", "wash", "", "cleaning", None, 5, "fix"])
            with self.subTest(kind=kind):
                self.assertEqual(
                    schedule_maintenance(day(5), kind, 4, TODAY, False, 0)["result"], "invalid")

    def testRandomBadHours(self):
        for sample in range(40):
            hours = self.rng.choice([self.rng.uniform(-5, 0.99), self.rng.uniform(48.01, 200),
                                     "4", None, float("nan")])
            with self.subTest(hours=hours):
                self.assertEqual(
                    schedule_maintenance(day(5), "service", hours, TODAY, False, 0)["result"],
                    "invalid")

    def testRandomBadDates(self):
        for sample in range(30):
            bad = self.rng.choice(["2026-12-25", None, 20261225, 3.5])
            with self.subTest(bad=bad):
                self.assertEqual(
                    schedule_maintenance(bad, "service", 4, TODAY, False, 0)["result"], "invalid")
                self.assertEqual(
                    schedule_maintenance(day(5), "service", 4, bad, False, 0)["result"], "invalid")

    def testRandomBadVehicleCounts(self):
        for sample in range(30):
            bad = self.rng.choice([-self.rng.randint(1, 9), "2", None, 1.5, True])
            with self.subTest(bad=bad):
                self.assertEqual(
                    schedule_maintenance(day(5), "service", 4, TODAY, False, bad)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
