import random
import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcLateFee


class lateFeeRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
        self.dueTime = datetime(2026, 12, 23, 9, 0)
        self.returnTime = self.dueTime + timedelta(minutes=16)
        self.rates = [
            ("economy", 6),
            ("standard", 9),
            ("premium", 15)
        ]

    def testRandomFreeReturns(self):
        cases = [
            (-86400, -1),
            (0, 900)
        ]

        for minSecs, maxSecs in cases:
            for sample in range(20):
                lateSecs = self.rng.randint(minSecs, maxSecs)
                category, rate = self.rng.choice(self.rates)
                returnTime = self.dueTime + timedelta(seconds=lateSecs)

                with self.subTest(
                    category=category, lateSecs=lateSecs, sample=sample
                ):
                    result = calcLateFee(
                        category, self.dueTime, returnTime
                    )
                    self.assertEqual(result["chargedHrs"], 0)
                    self.assertEqual(result["feeAmt"], Decimal("0.00"))
                    self.assertAlmostEqual(
                        result["lateMins"], max(lateSecs, 0) / 60
                    )

    def testRandomChargeBands(self):
        cases = [
            (901, 4499, 1),
            (4501, 8099, 2),
            (8101, 11699, 3),
            (11701, 15299, 4),
            (83701, 87299, 24),
            (87301, 90899, 25)
        ]

        for minSecs, maxSecs, expectedHrs in cases:
            for sample in range(20):
                lateSecs = self.rng.randint(minSecs, maxSecs)
                category, rate = self.rng.choice(self.rates)
                categoryInput = self.rng.choice([
                    category, category.upper(), " " + category.title() + " "
                ])
                returnTime = self.dueTime + timedelta(seconds=lateSecs)
                expectedFee = Decimal(expectedHrs * rate)

                with self.subTest(
                    category=categoryInput, lateSecs=lateSecs, sample=sample
                ):
                    result = calcLateFee(
                        categoryInput, self.dueTime, returnTime
                    )
                    self.assertEqual(result["carCategory"], category)
                    self.assertEqual(result["chargedHrs"], expectedHrs)
                    self.assertEqual(result["hourlyRate"], Decimal(rate))
                    self.assertEqual(result["feeAmt"], expectedFee)
                    self.assertAlmostEqual(
                        result["lateMins"], lateSecs / 60
                    )

    def testRandomWholeChargeableHours(self):
        for sample in range(40):
            expectedHrs = self.rng.randint(1, 72)
            category, rate = self.rng.choice(self.rates)
            returnTime = self.dueTime + timedelta(
                minutes=15, hours=expectedHrs
            )

            with self.subTest(
                category=category, expectedHrs=expectedHrs, sample=sample
            ):
                result = calcLateFee(
                    category, self.dueTime, returnTime
                )
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(
                    result["feeAmt"], Decimal(expectedHrs * rate)
                )

    def testRandomFractionalSeconds(self):
        for sample in range(20):
            wholeHrs = self.rng.randint(0, 72)
            microseconds = self.rng.randint(1, 999999)
            category, rate = self.rng.choice(self.rates)
            returnTime = self.dueTime + timedelta(
                minutes=15, hours=wholeHrs, microseconds=microseconds
            )
            expectedHrs = wholeHrs + 1

            with self.subTest(
                category=category, wholeHrs=wholeHrs,
                microseconds=microseconds, sample=sample
            ):
                result = calcLateFee(
                    category, self.dueTime, returnTime
                )
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(
                    result["feeAmt"], Decimal(expectedHrs * rate)
                )

    def testRandomAwareTimes(self):
        cases = [
            (-86400, -1, 0),
            (0, 900, 0),
            (901, 4499, 1),
            (4501, 8099, 2),
            (83701, 87299, 24)
        ]
        dueUtc = self.dueTime.replace(tzinfo=timezone.utc)

        for minSecs, maxSecs, expectedHrs in cases:
            for sample in range(10):
                lateSecs = self.rng.randint(minSecs, maxSecs)
                category, rate = self.rng.choice(self.rates)
                dueZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                returnZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                dueTime = dueUtc.astimezone(dueZone)
                returnUtc = dueUtc + timedelta(seconds=lateSecs)
                returnTime = returnUtc.astimezone(returnZone)

                with self.subTest(
                    category=category, lateSecs=lateSecs, sample=sample,
                    dueTime=dueTime, returnTime=returnTime
                ):
                    result = calcLateFee(
                        category, dueTime, returnTime
                    )
                    self.assertEqual(result["chargedHrs"], expectedHrs)
                    self.assertEqual(
                        result["feeAmt"], Decimal(expectedHrs * rate)
                    )
                    self.assertAlmostEqual(
                        result["lateMins"], max(lateSecs, 0) / 60
                    )

    def testRandomNonTextCategories(self):
        invalidCategories = [None, True, False, 42, 3.5, [], {}]

        for sample in range(20):
            category = self.rng.choice(invalidCategories)

            with self.subTest(category=category, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Vehicle category must be text."
                ):
                    calcLateFee(
                        category, self.dueTime, self.returnTime
                    )

    def testRandomUnknownCategories(self):
        for sample in range(20):
            category = "unknown" + str(self.rng.randint(1000, 9999))

            with self.subTest(category=category, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Unknown vehicle category."
                ):
                    calcLateFee(
                        category, self.dueTime, self.returnTime
                    )

    def testRandomInvalidDueTimes(self):
        invalidTimes = [
            None, "2026-12-23 09:00", 42, True, [], {},
            date(2026, 12, 23)
        ]

        for sample in range(20):
            dueTime = self.rng.choice(invalidTimes)

            with self.subTest(dueTime=dueTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Due time must be a datetime."
                ):
                    calcLateFee(
                        "economy", dueTime, self.returnTime
                    )

    def testRandomInvalidReturnTimes(self):
        invalidTimes = [
            None, "2026-12-23 09:16", 42, True, [], {},
            date(2026, 12, 23)
        ]

        for sample in range(20):
            returnTime = self.rng.choice(invalidTimes)

            with self.subTest(returnTime=returnTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Return time must be a datetime."
                ):
                    calcLateFee(
                        "economy", self.dueTime, returnTime
                    )

    def testRandomMixedTimeZones(self):
        for awareDue in [True, False]:
            for sample in range(10):
                timeZone = timezone(
                    timedelta(hours=self.rng.randint(-12, 14))
                )
                dueTime = self.dueTime
                returnTime = self.returnTime

                if awareDue:
                    dueTime = dueTime.replace(tzinfo=timeZone)
                else:
                    returnTime = returnTime.replace(tzinfo=timeZone)

                with self.subTest(
                    awareDue=awareDue, sample=sample,
                    dueTime=dueTime, returnTime=returnTime
                ):
                    with self.assertRaisesRegex(
                        ValueError,
                        "Due and return times must use compatible time zones."
                    ):
                        calcLateFee("economy", dueTime, returnTime)