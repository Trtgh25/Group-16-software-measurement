# VF4 Schedule maintenance - symbolic execution testing
# Symbolic inputs: D date, T today, K kind (tidied), H hours, V vehicles already in maintenance,
# C clash flag. U (urgent repair) means K = repair and D = T.
# Each test covers one feasible path of the symbolic execution tree, with its path condition above it.

import unittest
from datetime import date, timedelta

from fleet.schedule_maintenance import schedule_maintenance

TODAY = date(2026, 12, 21)


def day(n):
    return TODAY + timedelta(days=n)


class scheduleMaintenanceSymbolicTests(unittest.TestCase):

    # P1: D is not a date OR T is not a date
    def testP1BadDates(self):
        self.assertEqual(schedule_maintenance("x", "service", 4, TODAY, False, 0)["result"], "invalid")
        self.assertEqual(schedule_maintenance(day(1), "service", 4, 7, False, 0)["result"], "invalid")

    # P2: D and T are dates AND D < T
    def testP2Past(self):
        self.assertEqual(schedule_maintenance(day(-1), "service", 4, TODAY, False, 0)["result"], "invalid")

    # P3: D >= T AND K not in (service, repair, inspection)
    def testP3BadKind(self):
        self.assertEqual(schedule_maintenance(day(1), "paint", 4, TODAY, False, 0)["result"], "invalid")

    # P4: K valid AND (H is not a number OR not 1 <= H <= 48)
    def testP4BadHours(self):
        self.assertEqual(schedule_maintenance(day(1), "service", "4", TODAY, False, 0)["result"], "invalid")
        self.assertEqual(schedule_maintenance(day(1), "service", 70, TODAY, False, 0)["result"], "invalid")

    # P5: 1 <= H <= 48 AND (V is not an int OR V < 0)
    def testP5BadCount(self):
        self.assertEqual(schedule_maintenance(day(1), "service", 4, TODAY, False, -1)["result"], "invalid")
        self.assertEqual(schedule_maintenance(day(1), "service", 4, TODAY, False, "0")["result"], "invalid")

    # P6: V >= 0 AND C AND not U
    def testP6ClashNotUrgent(self):
        self.assertEqual(schedule_maintenance(day(1), "repair", 4, TODAY, True, 0)["result"], "rejected")

    # P7: not (C and not U) AND V >= 2
    def testP7DayFull(self):
        self.assertEqual(schedule_maintenance(day(1), "service", 4, TODAY, False, 2)["result"], "rejected")
        self.assertEqual(schedule_maintenance(day(0), "repair", 4, TODAY, True, 2)["result"], "rejected")

    # P8: not (C and not U) AND V < 2
    def testP8Scheduled(self):
        self.assertEqual(schedule_maintenance(day(1), "service", 4, TODAY, False, 1)["result"], "scheduled")
        self.assertEqual(schedule_maintenance(day(0), "repair", 4, TODAY, True, 1)["result"], "scheduled")


if __name__ == "__main__":
    unittest.main()
