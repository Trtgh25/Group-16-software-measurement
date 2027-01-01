import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcLateFee


class lateFeeSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.dueTime = datetime(2026, 12, 23, 9, 0)
        self.returnTime = self.dueTime + timedelta(minutes=16)

    def testS01CategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcLateFee(None, self.dueTime, self.returnTime)

    def testS02UnknownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcLateFee("luxury", self.dueTime, self.returnTime)

    def testS03DueType(self):
        with self.assertRaisesRegex(
            ValueError, "Due time must be a datetime."
        ):
            calcLateFee("economy", None, self.returnTime)

    def testS04ReturnType(self):
        with self.assertRaisesRegex(
            ValueError, "Return time must be a datetime."
        ):
            calcLateFee("economy", self.dueTime, None)

    def testS05MixedTimeZones(self):
        returnTime = self.returnTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Due and return times must use compatible time zones."
        ):
            calcLateFee("economy", self.dueTime, returnTime)

    def testS06EarlyReturn(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime - timedelta(hours=1)
        )

        self.assertEqual(result["lateMins"], 0)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testS07WithinGrace(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=15)
        )

        self.assertEqual(result["lateMins"], 15)
        self.assertEqual(result["chargedHrs"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testS08WholeChargeableHour(self):
        result = calcLateFee(
            "economy",
            self.dueTime,
            self.dueTime + timedelta(minutes=75)
        )

        self.assertEqual(result["lateMins"], 75)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testS09RoundedChargeableHour(self):
        result = calcLateFee(
            "economy", self.dueTime, self.returnTime
        )

        self.assertEqual(result["lateMins"], 16)
        self.assertEqual(result["chargedHrs"], 1)
        self.assertEqual(result["feeAmt"], Decimal("6.00"))

    def testS10AwareTimes(self):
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