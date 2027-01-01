import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcCancelFee


class cancellationBranchTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 20, 9, 0)
        self.cancelTime = self.startTime - timedelta(hours=12)

    def testFreeCancellation(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=48)
        )

        self.assertEqual(result["feePct"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testStandardCancellation(self):
        result = calcCancelFee(100, self.startTime, self.cancelTime)

        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("25.00"))

    def testLateCancellation(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=1)
        )

        self.assertEqual(result["feePct"], 50)
        self.assertEqual(result["feeAmt"], Decimal("50.00"))

    def testCancellationAtStart(self):
        result = calcCancelFee(100, self.startTime, self.startTime)

        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testNoShow(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime, noShow=True
        )

        self.assertTrue(result["noShow"])
        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testAwareTimes(self):
        startTime = self.startTime.replace(
            tzinfo=timezone(timedelta(hours=2))
        )
        cancelTime = datetime(2026, 12, 20, 5, 30, tzinfo=timezone.utc)
        result = calcCancelFee(100, startTime, cancelTime)

        self.assertEqual(result["noticeHrs"], 1.5)
        self.assertEqual(result["feePct"], 50)
        self.assertEqual(result["feeAmt"], Decimal("50.00"))

    def testChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcCancelFee(None, self.startTime, self.cancelTime)

    def testChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcCancelFee(True, self.startTime, self.cancelTime)

    def testChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcCancelFee(float("inf"), self.startTime, self.cancelTime)

    def testChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcCancelFee(-1, self.startTime, self.cancelTime)

    def testStartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start time must be a datetime."
        ):
            calcCancelFee(100, None, self.cancelTime)

    def testCancellationType(self):
        with self.assertRaisesRegex(
            ValueError, "Cancellation time must be a datetime."
        ):
            calcCancelFee(100, self.startTime, None)

    def testNoShowType(self):
        with self.assertRaisesRegex(
            ValueError, "No-show flag must be a boolean."
        ):
            calcCancelFee(100, self.startTime, self.cancelTime, "False")

    def testMixedTimeZones(self):
        cancelTime = self.cancelTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Start and cancellation times must use compatible time zones."
        ):
            calcCancelFee(100, self.startTime, cancelTime)

    def testNoShowBeforeStart(self):
        with self.assertRaisesRegex(
            ValueError,
            "A no-show cannot be recorded before the start time."
        ):
            calcCancelFee(
                100, self.startTime, self.cancelTime, noShow=True
            )