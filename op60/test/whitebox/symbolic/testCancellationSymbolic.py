import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcCancelFee


class cancellationSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 20, 9, 0)
        self.cancelTime = self.startTime - timedelta(hours=12)

    def testS01ChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcCancelFee(None, self.startTime, self.cancelTime)

    def testS02ChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcCancelFee(float("inf"), self.startTime, self.cancelTime)

    def testS03ChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcCancelFee(-1, self.startTime, self.cancelTime)

    def testS04StartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start time must be a datetime."
        ):
            calcCancelFee(100, None, self.cancelTime)

    def testS05CancellationType(self):
        with self.assertRaisesRegex(
            ValueError, "Cancellation time must be a datetime."
        ):
            calcCancelFee(100, self.startTime, None)

    def testS06NoShowType(self):
        with self.assertRaisesRegex(
            ValueError, "No-show flag must be a boolean."
        ):
            calcCancelFee(100, self.startTime, self.cancelTime, "False")

    def testS07MixedTimeZones(self):
        cancelTime = self.cancelTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Start and cancellation times must use compatible time zones."
        ):
            calcCancelFee(100, self.startTime, cancelTime)

    def testS08EarlyNoShow(self):
        with self.assertRaisesRegex(
            ValueError,
            "A no-show cannot be recorded before the start time."
        ):
            calcCancelFee(
                100, self.startTime, self.cancelTime, noShow=True
            )

    def testS09FreeCancellation(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=48)
        )

        self.assertEqual(result["feePct"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testS10StandardCancellation(self):
        result = calcCancelFee(100, self.startTime, self.cancelTime)

        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("25.00"))

    def testS11LateCancellation(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=1)
        )

        self.assertEqual(result["feePct"], 50)
        self.assertEqual(result["feeAmt"], Decimal("50.00"))

    def testS12CancellationAtStart(self):
        result = calcCancelFee(100, self.startTime, self.startTime)

        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testS13NoShow(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime, noShow=True
        )

        self.assertTrue(result["noShow"])
        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testS14AwareTimes(self):
        startTime = self.startTime.replace(
            tzinfo=timezone(timedelta(hours=2))
        )
        cancelTime = datetime(2026, 12, 20, 5, 30, tzinfo=timezone.utc)
        result = calcCancelFee(100, startTime, cancelTime)

        self.assertEqual(result["noticeHrs"], 1.5)
        self.assertEqual(result["feePct"], 50)
        self.assertEqual(result["feeAmt"], Decimal("50.00"))