import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcLateFee


class lateFeeBranchTests(unittest.TestCase):

    def setUp(self):
        self.dueTime = datetime(2026, 12, 23, 9, 0)
        self.returnTime = self.dueTime + timedelta(minutes=16)

    def testCategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcLateFee(None, self.dueTime, self.returnTime)

    def testUnknownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcLateFee("luxury", self.dueTime, self.returnTime)

    def testDueType(self):
        with self.assertRaisesRegex(
            ValueError, "Due time must be a datetime."
        ):
            calcLateFee("economy", None, self.returnTime)

    def testReturnType(self):
        with self.assertRaisesRegex(
            ValueError, "Return time must be a datetime."
        ):
            calcLateFee("economy", self.dueTime, None)

    def testMixedTimeZones(self):
        returnTime = self.returnTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Due and return times must use compatible time zones."
        ):
            calcLateFee("economy", self.dueTime, returnTime)

    def testEarlyReturn(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime - timedelta(hours=1)
        )

        self.assertEqual(result["lateMins"], 0)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testWithinGrace(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=15)
        )

        self.assertEqual(result["lateMins"], 15)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testWholeChargeableHour(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=75)
        )

        self.assertEqual(result["lateMins"], 75)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testRoundedChargeableHour(self):
        result = calcLateFee(
            "economy", self.dueTime, self.returnTime
        )

        self.assertEqual(result["lateMins"], 16)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testAwareTimes(self):
        dueTime = self.dueTime.replace(
            tzinfo=timezone(timedelta(hours=2))
        )
        returnTime = datetime(
            2026, 12, 23, 7, 16, tzinfo=timezone.utc
        )
        result = calcLateFee("economy", dueTime, returnTime)

        self.assertEqual(result["lateMins"], 16)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))