import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcTimeCharge


class pricingConcolicTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 14, 9, 0)
        self.endTime = self.startTime + timedelta(hours=1)

    def testC01WholeHourSeed(self):
        result = calcTimeCharge(
            "economy", self.startTime, self.endTime
        )

        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["timeCharge"], Decimal("4.00"))

    def testC02FlipCapCondition(self):
        endTime = self.startTime + timedelta(hours=10)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 10)
        self.assertEqual(result["timeCharge"], Decimal("32.00"))

    def testC03FlipRoundingCondition(self):
        endTime = self.startTime + timedelta(hours=1, minutes=1)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 2)
        self.assertEqual(result["timeCharge"], Decimal("8.00"))

    def testC04FlipCapAfterRounding(self):
        endTime = self.startTime + timedelta(hours=9, minutes=1)

        result = calcTimeCharge(
            "economy", self.startTime, endTime
        )

        self.assertEqual(result["chargedHrs"], 10)
        self.assertEqual(result["timeCharge"], Decimal("32.00"))

    def testC05FlipMinimumDurationCondition(self):
        endTime = self.startTime + timedelta(minutes=30)

        with self.assertRaisesRegex(
            ValueError, "Minimum booking duration is one hour"
        ):
            calcTimeCharge("economy", self.startTime, endTime)

    def testC06FlipPositiveDurationCondition(self):
        with self.assertRaisesRegex(
            ValueError, "End time must be after start time"
        ):
            calcTimeCharge(
                "economy", self.startTime, self.startTime
            )

    def testC07FlipCategoryTypeCondition(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text"
        ):
            calcTimeCharge(123, self.startTime, self.endTime)

    def testC08FlipKnownCategoryCondition(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category"
        ):
            calcTimeCharge("unknown", self.startTime, self.endTime)

    def testC09FlipStartTypeCondition(self):
        with self.assertRaisesRegex(
            ValueError, "Start time must be a datetime"
        ):
            calcTimeCharge("economy", None, self.endTime)

    def testC10FlipEndTypeCondition(self):
        with self.assertRaisesRegex(
            ValueError, "End time must be a datetime"
        ):
            calcTimeCharge("economy", self.startTime, None)

    def testC11FlipTimeZoneCompatibility(self):
        endTime = self.endTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError, "compatible time zones"
        ):
            calcTimeCharge("economy", self.startTime, endTime)