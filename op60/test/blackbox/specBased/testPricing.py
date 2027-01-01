import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcTimeCharge


class pricingSpecTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 14, 9, 0)

    def testVehicleRates(self):
        cases = [
            ("economy", "4.00"),
            ("standard", "6.00"),
            ("premium", "10.00")
        ]

        for category, expected in cases:
            with self.subTest(category=category):
                endTime = self.startTime + timedelta(hours=1)
                result = calcTimeCharge(category, self.startTime, endTime)
                self.assertEqual(result["timeCharge"], Decimal(expected))

    def testHourlyRounding(self):
        cases = [
            (timedelta(hours=1), 1, "4.00"),
            (timedelta(hours=1, seconds=1), 2, "8.00"),
            (timedelta(hours=1, minutes=10), 2, "8.00"),
            (timedelta(hours=2), 2, "8.00")
        ]

        for duration, expectedHrs, expectedPrice in cases:
            with self.subTest(duration=duration):
                endTime = self.startTime + duration
                result = calcTimeCharge("economy", self.startTime, endTime)
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(
                    result["timeCharge"], Decimal(expectedPrice)
                )

    def testDailyCaps(self):
        cases = [
            ("economy", timedelta(hours=7), "28.00"),
            ("economy", timedelta(hours=8), "32.00"),
            ("economy", timedelta(hours=8, seconds=1), "32.00"),
            ("economy", timedelta(hours=24), "32.00"),
            ("economy", timedelta(hours=24, seconds=1), "36.00"),
            ("economy", timedelta(hours=26), "40.00"),
            ("economy", timedelta(hours=48), "64.00"),
            ("economy", timedelta(hours=49), "68.00"),
            ("standard", timedelta(hours=10), "48.00"),
            ("premium", timedelta(hours=10), "80.00")
        ]

        for category, duration, expected in cases:
            with self.subTest(category=category, duration=duration):
                endTime = self.startTime + duration
                result = calcTimeCharge(category, self.startTime, endTime)
                self.assertEqual(result["timeCharge"], Decimal(expected))

    def testChargeBreakdown(self):
        endTime = self.startTime + timedelta(hours=1, minutes=10)
        result = calcTimeCharge("economy", self.startTime, endTime)

        self.assertEqual(result["carCategory"], "economy")
        self.assertAlmostEqual(result["durationHrs"], 7 / 6)
        self.assertEqual(result["chargedHrs"], 2)
        self.assertIsInstance(result["timeCharge"], Decimal)
        self.assertEqual(str(result["timeCharge"]), "8.00")

    def testCategoryNormalisation(self):
        endTime = self.startTime + timedelta(hours=1)
        result = calcTimeCharge(" Standard ", self.startTime, endTime)

        self.assertEqual(result["carCategory"], "standard")
        self.assertEqual(result["timeCharge"], Decimal("6.00"))

    def testInvalidCategories(self):
        endTime = self.startTime + timedelta(hours=1)

        for category in ["", "unknown", None, 42]:
            with self.subTest(category=category):
                with self.assertRaises(ValueError):
                    calcTimeCharge(category, self.startTime, endTime)

    def testInvalidStartTimes(self):
        endTime = self.startTime + timedelta(hours=1)

        for startTime in [None, "2026-12-14", 123]:
            with self.subTest(startTime=startTime):
                with self.assertRaises(ValueError):
                    calcTimeCharge("economy", startTime, endTime)

    def testInvalidEndTimes(self):
        for endTime in [None, "2026-12-14", 123]:
            with self.subTest(endTime=endTime):
                with self.assertRaises(ValueError):
                    calcTimeCharge("economy", self.startTime, endTime)

    def testEndMustFollowStartTime(self):
        cases = [
            self.startTime,
            self.startTime - timedelta(hours=1)
        ]

        for endTime in cases:
            with self.subTest(endTime=endTime):
                with self.assertRaises(ValueError):
                    calcTimeCharge("economy", self.startTime, endTime)

    def testMinimumDuration(self):
        cases = [
            timedelta(seconds=1),
            timedelta(minutes=59, seconds=59)
        ]

        for duration in cases:
            with self.subTest(duration=duration):
                endTime = self.startTime + duration

                with self.assertRaises(ValueError):
                    calcTimeCharge("economy", self.startTime, endTime)

    def testMixedTimeZones(self):
        endTime = self.startTime.replace(tzinfo=timezone.utc)
        endTime = endTime + timedelta(hours=1)

        with self.assertRaises(ValueError):
            calcTimeCharge("economy", self.startTime, endTime)