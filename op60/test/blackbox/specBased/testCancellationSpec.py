import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcCancelFee, calcMembershipDiscount, calcPromoDiscount


class cancellationSpecTests(unittest.TestCase):

    def setUp(self):
        self.startTime = datetime(2026, 12, 20, 9, 0)
        self.cancelTime = self.startTime - timedelta(hours=12)
        self.timeCharge = Decimal("100.00")

    def testCancellationBands(self):
        cases = [
            (timedelta(hours=48), 0, "0.00"),
            (timedelta(hours=24), 0, "0.00"),
            (timedelta(hours=23), 25, "25.00"),
            (timedelta(hours=2), 25, "25.00"),
            (timedelta(hours=1), 50, "50.00"),
            (timedelta(minutes=1), 50, "50.00"),
            (timedelta(0), 100, "100.00"),
            (timedelta(hours=-1), 100, "100.00")
        ]

        for notice, expectedPct, expectedFee in cases:
            with self.subTest(notice=notice):
                result = calcCancelFee(
                    self.timeCharge,
                    self.startTime,
                    self.startTime - notice
                )
                self.assertEqual(result["feePct"], expectedPct)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testBoundarySeconds(self):
        cases = [
            (timedelta(hours=24, seconds=1), 0),
            (timedelta(hours=24), 0),
            (timedelta(hours=24) - timedelta(seconds=1), 25),
            (timedelta(hours=2, seconds=1), 25),
            (timedelta(hours=2), 25),
            (timedelta(hours=2) - timedelta(seconds=1), 50),
            (timedelta(seconds=1), 50),
            (timedelta(0), 100),
            (timedelta(seconds=-1), 100)
        ]

        for notice, expectedPct in cases:
            with self.subTest(notice=notice):
                result = calcCancelFee(
                    self.timeCharge,
                    self.startTime,
                    self.startTime - notice
                )
                self.assertEqual(result["feePct"], expectedPct)
                self.assertEqual(result["feeAmt"], Decimal(expectedPct))

    def testNoShows(self):
        cases = [
            timedelta(0),
            timedelta(minutes=1),
            timedelta(hours=1)
        ]

        for delay in cases:
            with self.subTest(delay=delay):
                result = calcCancelFee(
                    self.timeCharge,
                    self.startTime,
                    self.startTime + delay,
                    noShow=True
                )
                self.assertTrue(result["noShow"])
                self.assertEqual(result["feePct"], 100)
                self.assertEqual(result["feeAmt"], Decimal("100.00"))

    def testNoShowBeforeStart(self):
        cases = [
            timedelta(hours=24),
            timedelta(hours=1),
            timedelta(seconds=1)
        ]

        for notice in cases:
            with self.subTest(notice=notice):
                with self.assertRaisesRegex(
                    ValueError,
                    "A no-show cannot be recorded before the start time."
                ):
                    calcCancelFee(
                        self.timeCharge,
                        self.startTime,
                        self.startTime - notice,
                        noShow=True
                    )

    def testFeeRounding(self):
        cases = [
            (12, "10.01", "2.50"),
            (12, "10.02", "2.51"),
            (12, "10.03", "2.51"),
            (1, "10.00", "5.00"),
            (1, "10.01", "5.01"),
            (1, "10.02", "5.01")
        ]

        for noticeHrs, timeCharge, expectedFee in cases:
            with self.subTest(noticeHrs=noticeHrs, timeCharge=timeCharge):
                result = calcCancelFee(
                    Decimal(timeCharge),
                    self.startTime,
                    self.startTime - timedelta(hours=noticeHrs)
                )
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testTimeChargeRounding(self):
        cases = [
            ("10.014", "10.01", "2.50"),
            ("10.015", "10.02", "2.51")
        ]

        for timeCharge, expectedCharge, expectedFee in cases:
            with self.subTest(timeCharge=timeCharge):
                result = calcCancelFee(
                    Decimal(timeCharge), self.startTime, self.cancelTime
                )
                self.assertEqual(
                    result["timeCharge"], Decimal(expectedCharge)
                )
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testZeroCharge(self):
        cases = [
            (48, False),
            (12, False),
            (1, False),
            (0, False),
            (-1, False),
            (0, True)
        ]

        for noticeHrs, noShow in cases:
            with self.subTest(noticeHrs=noticeHrs, noShow=noShow):
                result = calcCancelFee(
                    0,
                    self.startTime,
                    self.startTime - timedelta(hours=noticeHrs),
                    noShow=noShow
                )
                self.assertEqual(result["timeCharge"], Decimal("0.00"))
                self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testChargeBreakdown(self):
        result = calcCancelFee(
            self.timeCharge, self.startTime, self.cancelTime
        )

        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["noticeHrs"], 12)
        self.assertFalse(result["noShow"])
        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("25.00"))
        self.assertIsInstance(result["timeCharge"], Decimal)
        self.assertIsInstance(result["feeAmt"], Decimal)
        self.assertEqual(str(result["feeAmt"]), "25.00")

    def testNumericChargeTypes(self):
        for timeCharge in [100, 100.0, Decimal("100.00")]:
            with self.subTest(timeCharge=timeCharge):
                result = calcCancelFee(
                    timeCharge, self.startTime, self.cancelTime
                )
                self.assertEqual(result["timeCharge"], Decimal("100.00"))
                self.assertEqual(result["feeAmt"], Decimal("25.00"))

    def testInvalidChargeTypes(self):
        for timeCharge in [None, "100", True, False, [], {}]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be a number."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testNonFiniteCharges(self):
        cases = [
            float("nan"), float("inf"), float("-inf"),
            Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")
        ]

        for timeCharge in cases:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be finite."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testNegativeCharges(self):
        for timeCharge in [-1, -0.001, Decimal("-0.01")]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaisesRegex(
                    ValueError, "Time charge cannot be negative."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testInvalidStartTimes(self):
        cases = [
            None, "2026-12-20 09:00", 42, True,
            date(2026, 12, 20)
        ]

        for startTime in cases:
            with self.subTest(startTime=startTime):
                with self.assertRaisesRegex(
                    ValueError, "Start time must be a datetime."
                ):
                    calcCancelFee(
                        self.timeCharge, startTime, self.cancelTime
                    )

    def testInvalidCancellationTimes(self):
        cases = [
            None, "2026-12-19 21:00", 42, True,
            date(2026, 12, 19)
        ]

        for cancelTime in cases:
            with self.subTest(cancelTime=cancelTime):
                with self.assertRaisesRegex(
                    ValueError, "Cancellation time must be a datetime."
                ):
                    calcCancelFee(
                        self.timeCharge, self.startTime, cancelTime
                    )

    def testInvalidNoShowFlags(self):
        for noShow in [None, "False", "True", 0, 1, [], {}]:
            with self.subTest(noShow=noShow):
                with self.assertRaisesRegex(
                    ValueError, "No-show flag must be a boolean."
                ):
                    calcCancelFee(
                        self.timeCharge,
                        self.startTime,
                        self.cancelTime,
                        noShow
                    )

    def testMixedTimeZones(self):
        cases = [
            (
                self.startTime.replace(tzinfo=timezone.utc),
                self.cancelTime
            ),
            (
                self.startTime,
                self.cancelTime.replace(tzinfo=timezone.utc)
            )
        ]

        for startTime, cancelTime in cases:
            with self.subTest(startTime=startTime, cancelTime=cancelTime):
                with self.assertRaisesRegex(
                    ValueError,
                    "Start and cancellation times must use compatible time zones."
                ):
                    calcCancelFee(
                        self.timeCharge, startTime, cancelTime
                    )

    def testCompatibleTimeZones(self):
        cases = [
            (
                self.startTime.replace(tzinfo=timezone.utc),
                self.cancelTime.replace(tzinfo=timezone.utc),
                12,
                25
            ),
            (
                self.startTime.replace(
                    tzinfo=timezone(timedelta(hours=2))
                ),
                datetime(2026, 12, 20, 5, 30, tzinfo=timezone.utc),
                1.5,
                50
            )
        ]

        for startTime, cancelTime, expectedNotice, expectedPct in cases:
            with self.subTest(startTime=startTime, cancelTime=cancelTime):
                result = calcCancelFee(
                    self.timeCharge, startTime, cancelTime
                )
                self.assertEqual(result["noticeHrs"], expectedNotice)
                self.assertEqual(result["feePct"], expectedPct)
                self.assertEqual(result["feeAmt"], Decimal(expectedPct))

    def testDiscountedChargeBasis(self):
        membershipResult = calcMembershipDiscount(
            "silver", self.timeCharge
        )
        promoResult = calcPromoDiscount(
            "SAVE10",
            membershipResult["finalTimeCharge"],
            self.startTime.date()
        )
        result = calcCancelFee(
            promoResult["finalTimeCharge"],
            self.startTime,
            self.cancelTime
        )

        self.assertEqual(result["timeCharge"], Decimal("85.50"))
        self.assertEqual(result["feePct"], 25)
        self.assertEqual(result["feeAmt"], Decimal("21.38"))