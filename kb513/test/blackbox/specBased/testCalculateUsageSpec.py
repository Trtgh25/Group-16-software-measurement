# VF10 Fleet usage report - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.calculate_usage import calculate_usage


def usage(status="available", booked=50, period=100, maintenance=0, days=30):
    return calculate_usage(status, booked, period, maintenance, days)


class calculateUsageSpecTests(unittest.TestCase):

    # Valid partition: a normal vehicle
    def testNormal(self):
        result = usage()
        self.assertEqual(result["result"], "normal")
        self.assertEqual(result["usage_percent"], 50.0)
        self.assertEqual(result["maintenance_flag"], False)

    # Boundary: under 20% is underused, 20 to 80% is normal, over 80% is overused
    def testLevelBoundaries(self):
        cases = [(0, "underused"), (19, "underused"), (19.99, "underused"), (20, "normal"),
                 (50, "normal"), (80, "normal"), (80.01, "overused"), (81, "overused"),
                 (100, "overused")]
        for booked, expected in cases:
            with self.subTest(booked=booked):
                self.assertEqual(usage(booked=booked)["result"], expected)

    # Boundary: the period is not 100 hours
    def testOtherPeriod(self):
        self.assertEqual(usage(booked=33, period=168)["result"], "underused")
        self.assertEqual(usage(booked=34, period=168)["result"], "normal")
        self.assertEqual(usage(booked=135, period=168)["result"], "overused")
        self.assertEqual(usage(booked=134, period=168)["result"], "normal")

    # Boundary: maintenance flag when more than 30% of the period
    def testMaintenanceBoundary(self):
        cases = [(0, False), (29, False), (30, False), (30.01, True), (31, True), (100, True)]
        for hours, expected in cases:
            with self.subTest(hours=hours):
                self.assertEqual(usage(maintenance=hours)["maintenance_flag"], expected)

    # Retired vehicles are skipped
    def testRetiredSkipped(self):
        for status in ["retired", " Retired ", "RETIRED"]:
            with self.subTest(status=status):
                self.assertEqual(usage(status=status)["result"], "skipped")

    # A retired vehicle is skipped even if the other numbers are bad
    def testRetiredWithBadNumbers(self):
        self.assertEqual(calculate_usage("retired", -5, 0, None, 10)["result"], "skipped")

    # Other statuses are fine
    def testOtherStatuses(self):
        for status in ["available", "booked", "in_maintenance", "out_of_service", None]:
            with self.subTest(status=status):
                self.assertEqual(usage(status=status)["result"], "normal")

    # Boundary: the period must be above 0
    def testPeriod(self):
        for period in [0, -1, -100, 0.0, "100", None, True, float("nan")]:
            with self.subTest(period=period):
                self.assertEqual(usage(period=period)["result"], "invalid")
        self.assertEqual(usage(booked=0, period=0.5)["result"], "underused")

    # Boundary: booked hours cannot be negative or more than the period
    def testBookedHours(self):
        for booked in [-1, 100.01, 101, "50", None, True]:
            with self.subTest(booked=booked):
                self.assertEqual(usage(booked=booked)["result"], "invalid")
        self.assertEqual(usage(booked=100)["result"], "overused")

    # Maintenance hours also cannot be negative or more than the period
    def testMaintenanceHours(self):
        for hours in [-1, 101, "10", None]:
            with self.subTest(hours=hours):
                self.assertEqual(usage(maintenance=hours)["result"], "invalid")
        self.assertEqual(usage(maintenance=100)["maintenance_flag"], True)

    # Decimal hours: exactly 20%, 80% and 30% must not be hit by rounding errors
    def testDecimalHoursOnLimits(self):
        cases = [(2.26, 11.3, "normal"), (2.25, 11.3, "underused"), (2.27, 11.3, "normal"),
                 (0.2, 1.0, "normal"), (0.7, 3.5, "normal"), (0.3, 1.5, "normal"),
                 (9.04, 11.3, "normal"), (9.05, 11.3, "overused"), (0.8, 1.0, "normal"),
                 (2.4, 3.0, "normal"), (2.41, 3.0, "overused")]
        for booked, period, expected in cases:
            with self.subTest(booked=booked, period=period):
                self.assertEqual(usage(booked=booked, period=period)["result"], expected)

    # Decimal hours for the maintenance limit (exactly 30% is not flagged)
    def testDecimalMaintenanceLimit(self):
        self.assertEqual(usage(period=11.3, booked=5, maintenance=3.39)["maintenance_flag"], False)
        self.assertEqual(usage(period=11.3, booked=5, maintenance=3.4)["maintenance_flag"], True)
        self.assertEqual(usage(period=0.3, booked=0.1, maintenance=0.09)["maintenance_flag"], False)
        self.assertEqual(usage(period=0.7, booked=0.2, maintenance=0.21)["maintenance_flag"], False)

    # Infinite hours are not valid numbers
    def testInfiniteHours(self):
        inf = float("inf")
        for kwargs in [dict(period=inf), dict(booked=inf), dict(maintenance=inf)]:
            with self.subTest(**kwargs):
                self.assertEqual(usage(**kwargs)["result"], "invalid")

    # The days in service are not used by the story, so they make no difference
    def testDaysInServiceIgnored(self):
        self.assertEqual(usage(days=None)["result"], usage(days=1)["result"])


if __name__ == "__main__":
    unittest.main()
