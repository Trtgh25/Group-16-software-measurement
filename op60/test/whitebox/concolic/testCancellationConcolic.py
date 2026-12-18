import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcCancelFee


class cancellationConcolicTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 20, 9, 0)
        self.cancelTime = self.startTime - timedelta(hours=12)

    def testC01StandardSeed(self):
        result = calcCancelFee(100, self.startTime, self.cancelTime)

        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("25.00"))

    def testC02FlipTwoHourThreshold(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=1)
        )

        self.assertEqual(result["feePct"], 50)
        self.assertEqual(result["feeAmt"], Decimal("50.00"))

    def testC03FlipPositiveNotice(self):
        result = calcCancelFee(100, self.startTime, self.startTime)

        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testC04FlipFreeThreshold(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime - timedelta(hours=48)
        )

        self.assertEqual(result["feePct"], 0)
        self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testC05FlipNoShowStatus(self):
        result = calcCancelFee(
            100, self.startTime, self.startTime, noShow=True
        )

        self.assertTrue(result["noShow"])
        self.assertEqual(result["feePct"], 100)
        self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testC06FlipEarlyNoShow(self):
        with self.assertRaisesRegex(
            ValueError,
            "A no-show cannot be recorded before the start time."
        ):
            calcCancelFee(
                100, self.startTime, self.cancelTime, noShow=True
            )

    def testC07FlipTimeZoneAwareness(self):
        startTime = self.startTime.replace(tzinfo=timezone.utc)
        cancelTime = self.cancelTime.replace(tzinfo=timezone.utc)
        result = calcCancelFee(100, startTime, cancelTime)

        self.assertEqual(result["noticeHrs"], 12)
        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("25.00"))

    def testC08FlipTimeZoneCompatibility(self):
        startTime = self.startTime.replace(tzinfo=timezone.utc)

        with self.assertRaisesRegex(
            ValueError,
            "Start and cancellation times must use compatible time zones."
        ):
            calcCancelFee(100, startTime, self.cancelTime)

    def testC09FlipNoShowType(self):
        with self.assertRaisesRegex(
            ValueError, "No-show flag must be a boolean."
        ):
            calcCancelFee(100, self.startTime, self.cancelTime, "False")

    def testC10FlipCancellationType(self):
        with self.assertRaisesRegex(
            ValueError, "Cancellation time must be a datetime."
        ):
            calcCancelFee(100, self.startTime, None)

    def testC11FlipStartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start time must be a datetime."
        ):
            calcCancelFee(100, None, self.cancelTime)

    def testC12FlipNonNegativeCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcCancelFee(-1, self.startTime, self.cancelTime)

    def testC13FlipFiniteCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcCancelFee(float("inf"), self.startTime, self.cancelTime)

    def testC14FlipChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcCancelFee(None, self.startTime, self.cancelTime)

    def testC15FlipChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcCancelFee(True, self.startTime, self.cancelTime)