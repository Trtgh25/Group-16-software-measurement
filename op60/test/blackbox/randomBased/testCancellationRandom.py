import random
import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcCancelFee


class cancellationRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
        self.startTime = datetime(2026, 12, 20, 9, 0)
        self.cancelTime = self.startTime - timedelta(hours=12)

    def testRandomCancellationBands(self):
        cases = [
            (86400, 259200, 0),
            (7200, 86399, 25),
            (1, 7199, 50),
            (-86400, 0, 100)
        ]

        for minSecs, maxSecs, expectedPct in cases:
            for sample in range(40):
                noticeSecs = self.rng.randint(minSecs, maxSecs)
                chargePence = self.rng.randint(0, 100000)
                timeCharge = Decimal(chargePence) / 100
                cancelTime = self.startTime - timedelta(seconds=noticeSecs)
                feePence = (chargePence * expectedPct + 50) // 100

                with self.subTest(
                    noticeSecs=noticeSecs, timeCharge=timeCharge,
                    sample=sample
                ):
                    result = calcCancelFee(
                        timeCharge, self.startTime, cancelTime
                    )
                    self.assertEqual(result["feePct"], expectedPct)
                    self.assertEqual(
                        result["feeAmt"], Decimal(feePence) / 100
                    )
                    self.assertAlmostEqual(
                        result["noticeHrs"], noticeSecs / 3600
                    )
                    self.assertFalse(result["noShow"])

    def testRandomNoShows(self):
        for sample in range(40):
            delaySecs = self.rng.randint(0, 86400)
            chargePence = self.rng.randint(0, 100000)
            timeCharge = Decimal(chargePence) / 100
            cancelTime = self.startTime + timedelta(seconds=delaySecs)

            with self.subTest(
                delaySecs=delaySecs, timeCharge=timeCharge, sample=sample
            ):
                result = calcCancelFee(
                    timeCharge, self.startTime, cancelTime, noShow=True
                )
                self.assertTrue(result["noShow"])
                self.assertEqual(result["feePct"], 100)
                self.assertEqual(result["feeAmt"], timeCharge)

    def testRandomAwareTimes(self):
        cases = [
            (86400, 172800, 0),
            (7200, 86399, 25),
            (1, 7199, 50),
            (-86400, 0, 100)
        ]
        startUtc = self.startTime.replace(tzinfo=timezone.utc)

        for minSecs, maxSecs, expectedPct in cases:
            for sample in range(10):
                noticeSecs = self.rng.randint(minSecs, maxSecs)
                startZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                cancelZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                startTime = startUtc.astimezone(startZone)
                cancelUtc = startUtc - timedelta(seconds=noticeSecs)
                cancelTime = cancelUtc.astimezone(cancelZone)

                with self.subTest(
                    noticeSecs=noticeSecs, sample=sample,
                    startTime=startTime, cancelTime=cancelTime
                ):
                    result = calcCancelFee(100, startTime, cancelTime)
                    self.assertAlmostEqual(
                        result["noticeHrs"], noticeSecs / 3600
                    )
                    self.assertEqual(result["feePct"], expectedPct)
                    self.assertEqual(
                        result["feeAmt"], Decimal(expectedPct)
                    )

    def testRandomWrongChargeTypes(self):
        invalidCharges = [None, "100", True, False, [], {}]

        for sample in range(20):
            timeCharge = self.rng.choice(invalidCharges)

            with self.subTest(timeCharge=timeCharge, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be a number."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testRandomNonFiniteCharges(self):
        invalidCharges = [
            float("nan"), float("inf"), float("-inf"),
            Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")
        ]

        for sample in range(20):
            timeCharge = self.rng.choice(invalidCharges)

            with self.subTest(timeCharge=timeCharge, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be finite."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testRandomNegativeCharges(self):
        for sample in range(20):
            timeCharge = -Decimal(self.rng.randint(1, 100000)) / 100

            with self.subTest(timeCharge=timeCharge, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Time charge cannot be negative."
                ):
                    calcCancelFee(
                        timeCharge, self.startTime, self.cancelTime
                    )

    def testRandomInvalidStartTimes(self):
        invalidTimes = [
            None, "2026-12-20 09:00", 42, True, [], {},
            date(2026, 12, 20)
        ]

        for sample in range(20):
            startTime = self.rng.choice(invalidTimes)

            with self.subTest(startTime=startTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Start time must be a datetime."
                ):
                    calcCancelFee(100, startTime, self.cancelTime)

    def testRandomInvalidCancellationTimes(self):
        invalidTimes = [
            None, "2026-12-19 21:00", 42, True, [], {},
            date(2026, 12, 19)
        ]

        for sample in range(20):
            cancelTime = self.rng.choice(invalidTimes)

            with self.subTest(cancelTime=cancelTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Cancellation time must be a datetime."
                ):
                    calcCancelFee(100, self.startTime, cancelTime)

    def testRandomInvalidNoShowFlags(self):
        invalidFlags = [None, "False", "True", 0, 1, [], {}]

        for sample in range(20):
            noShow = self.rng.choice(invalidFlags)

            with self.subTest(noShow=noShow, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "No-show flag must be a boolean."
                ):
                    calcCancelFee(
                        100, self.startTime, self.cancelTime, noShow
                    )

    def testRandomMixedTimeZones(self):
        for awareStart in [True, False]:
            for sample in range(10):
                timeZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                startTime = self.startTime
                cancelTime = self.cancelTime

                if awareStart:
                    startTime = startTime.replace(tzinfo=timeZone)
                else:
                    cancelTime = cancelTime.replace(tzinfo=timeZone)

                with self.subTest(
                    awareStart=awareStart, sample=sample,
                    startTime=startTime, cancelTime=cancelTime
                ):
                    with self.assertRaisesRegex(
                        ValueError,
                        "Start and cancellation times must use compatible time zones."
                    ):
                        calcCancelFee(100, startTime, cancelTime)

    def testRandomEarlyNoShows(self):
        for sample in range(20):
            noticeSecs = self.rng.randint(1, 172800)
            cancelTime = self.startTime - timedelta(seconds=noticeSecs)

            with self.subTest(noticeSecs=noticeSecs, sample=sample):
                with self.assertRaisesRegex(
                    ValueError,
                    "A no-show cannot be recorded before the start time."
                ):
                    calcCancelFee(
                        100, self.startTime, cancelTime, noShow=True
                    )