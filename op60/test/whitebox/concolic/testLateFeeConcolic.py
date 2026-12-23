import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcLateFee


class lateFeeConcolicTests(unittest.TestCase):

    def setUp(self):
        self.dueTime = datetime(2026, 12, 23, 9, 0)
        self.returnTime = self.dueTime + timedelta(minutes=75)

    def testC01WholeHourSeed(self):
        result = calcLateFee(
            "economy", self.dueTime, self.returnTime
        )

        self.assertEqual(result["lateMins"], 75)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testC02FlipRounding(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=76)
        )

        self.assertEqual(result["lateMins"], 76)
        self.assertEqual(result["chargedHrs"], 2)
        self.assertEqual(result["feeAmt"], Decimal("12.00"))

    def testC03FlipGraceCondition(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=15)
        )

        self.assertEqual(result["lateMins"], 15)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testC04FlipEarlyReturnCondition(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime - timedelta(hours=1)
        )

        self.assertEqual(result["lateMins"], 0)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testC05FlipTimeZoneAwareness(self):
        dueTime = self.dueTime.replace(tzinfo=timezone.utc)
        returnTime = self.returnTime.replace(tzinfo=timezone.utc)
        result = calcLateFee("economy", dueTime, returnTime)

        self.assertEqual(result["lateMins"], 75)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testC06FlipTimeZoneCompatibility(self):
        dueTime = self.dueTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Due and return times must use compatible time zones."
        ):
            calcLateFee("economy", dueTime, self.returnTime)

    def testC07FlipReturnType(self):
        with self.assertRaisesRegex(
            ValueError, "Return time must be a datetime."
        ):
            calcLateFee("economy", self.dueTime, None)

    def testC08FlipDueType(self):
        with self.assertRaisesRegex(
            ValueError, "Due time must be a datetime."
        ):
            calcLateFee("economy", None, self.returnTime)

    def testC09FlipKnownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcLateFee("luxury", self.dueTime, self.returnTime)

    def testC10FlipCategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcLateFee(None, self.dueTime, self.returnTime)