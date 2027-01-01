import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcTimeCharge


class pricingSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 14, 9, 0)
        self.endTime = self.startTime + timedelta(hours=1)

    def testS1NonTextCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text"
        ):
            calcTimeCharge(123, self.startTime, self.endTime)

    def testS2UnknownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category"
        ):
            calcTimeCharge("unknown", self.startTime, self.endTime)

    def testS3InvalidStartTime(self):
        with self.assertRaisesRegex(
            ValueError, "Start time must be a datetime"
        ):
            calcTimeCharge("economy", None, self.endTime)

    def testS4InvalidEndTime(self):
        with self.assertRaisesRegex(
            ValueError, "End time must be a datetime"
        ):
            calcTimeCharge("economy", self.startTime, None)

    def testS5IncompatibleTimeZones(self):
        endTime = self.endTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError, "compatible time zones"
        ):
            calcTimeCharge("economy", self.startTime, endTime)

    def testS6NonPositiveDuration(self):
        endTime = self.startTime - timedelta(hours=1)

        with self.assertRaisesRegex(
            ValueError, "End time must be after start time"
        ):
            calcTimeCharge("economy", self.startTime, endTime)

    def testS7BelowMinimumDuration(self):
        endTime = self.startTime + timedelta(minutes=30)

        with self.assertRaisesRegex(
            ValueError, "Minimum booking duration is one hour"
        ):
            calcTimeCharge("economy", self.startTime, endTime)

    def testS8WholeHoursWithoutCap(self):
        result = calcTimeCharge(
            "economy", self.startTime, self.endTime
        )

        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["timeCharge"], Decimal("4.00"))

    def testS9WholeHoursWithCap(self):
        endTime = self.startTime + timedelta(hours=10)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 10)
        self.assertEqual(result["timeCharge"], Decimal("32.00"))

    def testS10PartialHoursWithoutCap(self):
        endTime = self.startTime + timedelta(hours=1, minutes=1)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 2)
        self.assertEqual(result["timeCharge"], Decimal("8.00"))

    def testS11PartialHoursWithCap(self):
        endTime = self.startTime + timedelta(hours=9, minutes=1)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 10)
        self.assertEqual(result["timeCharge"], Decimal("32.00"))