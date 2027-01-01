# VF10 Fleet usage report - symbolic execution testing
# Symbolic inputs: S status, B booked hours, P period hours, M maintenance hours.
# The share of the period is B / P. P1 to P4 stop early. After that the usage level
# has 3 outcomes (P5 to P7), and the maintenance flag is calculated as a value (M > 30% of P).
# Each test covers one feasible path of the symbolic execution tree, with its path condition above it.

import unittest

from fleet.calculate_usage import calculate_usage


class calculateUsageSymbolicTests(unittest.TestCase):

    # P1: S = retired
    def testP1Retired(self):
        self.assertEqual(calculate_usage("retired", 10, 100, 0, 5)["result"], "skipped")

    # P2: S != retired AND (P is not a number OR P < 0 OR P = 0)
    def testP2BadPeriod(self):
        self.assertEqual(calculate_usage("available", 10, 0, 0, 5)["result"], "invalid")
        self.assertEqual(calculate_usage("available", 10, "100", 0, 5)["result"], "invalid")

    # P3: P > 0 AND (B is not a number OR B < 0 OR B > P)
    def testP3BadBooked(self):
        self.assertEqual(calculate_usage("available", -1, 100, 0, 5)["result"], "invalid")
        self.assertEqual(calculate_usage("available", 101, 100, 0, 5)["result"], "invalid")

    # P4: B ok AND (M is not a number OR M < 0 OR M > P)
    def testP4BadMaintenance(self):
        self.assertEqual(calculate_usage("available", 10, 100, -1, 5)["result"], "invalid")
        self.assertEqual(calculate_usage("available", 10, 100, 101, 5)["result"], "invalid")

    # P5: all inputs ok AND B * 100 < 20 * P
    def testP5Underused(self):
        self.assertEqual(calculate_usage("available", 5, 100, 0, 5)["result"], "underused")

    # P6: B * 100 >= 20 * P AND B * 100 > 80 * P
    def testP6Overused(self):
        self.assertEqual(calculate_usage("available", 95, 100, 0, 5)["result"], "overused")

    # P7: 20 * P <= B * 100 <= 80 * P
    def testP7Normal(self):
        self.assertEqual(calculate_usage("available", 50, 100, 0, 5)["result"], "normal")

    # The maintenance flag on a path of each level (M * 100 > 30 * P)
    def testFlagOnEachLevel(self):
        for booked in [5, 50, 95]:
            with self.subTest(booked=booked):
                self.assertEqual(calculate_usage("available", booked, 100, 31, 5)["maintenance_flag"], True)
                self.assertEqual(calculate_usage("available", booked, 100, 30, 5)["maintenance_flag"], False)

    # P5/P7 edge with decimal hours: B * 100 = 20 * P exactly (2.26 * 100 = 20 * 11.3)
    def testDecimalEdgeOfP5AndP7(self):
        self.assertEqual(calculate_usage("available", 2.26, 11.3, 0, 5)["result"], "normal")
        self.assertEqual(calculate_usage("available", 2.25, 11.3, 0, 5)["result"], "underused")

    # P6/P7 edge with decimal hours: B * 100 = 80 * P exactly (9.04 * 100 = 80 * 11.3)
    def testDecimalEdgeOfP6AndP7(self):
        self.assertEqual(calculate_usage("available", 9.04, 11.3, 0, 5)["result"], "normal")
        self.assertEqual(calculate_usage("available", 9.05, 11.3, 0, 5)["result"], "overused")


if __name__ == "__main__":
    unittest.main()
