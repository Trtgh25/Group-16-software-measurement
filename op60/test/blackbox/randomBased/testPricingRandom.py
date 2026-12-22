import random
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcTimeCharge


class pricingRandomTests(unittest.TestCase):

    def testRandomWholeHourBookings(self):
        cases = [
            ("economy", 1, "4.00"),
            ("economy", 2, "8.00"),
            ("economy", 8, "32.00"),
            ("economy", 10, "32.00"),
            ("economy", 24, "32.00"),
            ("economy", 26, "40.00"),
            ("standard", 1, "6.00"),
            ("standard", 8, "48.00"),
            ("standard", 24, "48.00"),
            ("standard", 26, "60.00"),
            ("premium", 1, "10.00"),
            ("premium", 8, "80.00"),
            ("premium", 24, "80.00"),
            ("premium", 26, "100.00")
        ]

        for sample in range(40):
            category, durationHrs, expected = self.rng.choice(cases)
            endTime = self.startTime + timedelta(hours=durationHrs)

            with self.subTest(
                category=category,
                durationHrs=durationHrs,
                sample=sample
            ):
                result = calcTimeCharge(
                    category, self.startTime, endTime
                )

                self.assertEqual(result["chargedHrs"], durationHrs)
                self.assertEqual(
                    result["timeCharge"], Decimal(expected)
                )

    def testRandomNonTextCategories(self):
        invalidCategories = [None, True, False, 42, 3.5, [], {}]
        endTime = self.startTime + timedelta(hours=1)

        for sample in range(20):
            category = self.rng.choice(invalidCategories)

            with self.subTest(category=category, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Vehicle category must be text."
                ):
                    calcTimeCharge(
                        category, self.startTime, endTime
                    )

    def testRandomInvalidStartTypes(self):
        invalidTimes = [
            None, True, False, 42, 3.5, "2026-12-14 09:00", [], {}
        ]
        endTime = self.startTime + timedelta(hours=1)

        for sample in range(20):
            startTime = self.rng.choice(invalidTimes)

            with self.subTest(startTime=startTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Start time must be a datetime."
                ):
                    calcTimeCharge(
                        "economy", startTime, endTime
                    )

    def testRandomInvalidEndTypes(self):
        invalidTimes = [
            None, True, False, 42, 3.5, "2026-12-14 10:00", [], {}
        ]

        for sample in range(20):
            endTime = self.rng.choice(invalidTimes)

            with self.subTest(endTime=endTime, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "End time must be a datetime."
                ):
                    calcTimeCharge(
                        "economy", self.startTime, endTime
                    )

    def testRandomMixedTimeZones(self):
        for awareStart in [True, False]:
            for sample in range(10):
                offsetHrs = self.rng.randint(-12, 14)
                durationHrs = self.rng.randint(1, 48)
                timeZone = timezone(timedelta(hours=offsetHrs))
                startTime = self.startTime
                endTime = startTime + timedelta(hours=durationHrs)

                if awareStart:
                    startTime = startTime.replace(tzinfo=timeZone)
                else:
                    endTime = endTime.replace(tzinfo=timeZone)

                with self.subTest(
                    awareStart=awareStart,
                    offsetHrs=offsetHrs,
                    durationHrs=durationHrs,
                    sample=sample
                ):
                    with self.assertRaisesRegex(
                        ValueError,
                        "Start and end times must use compatible time zones."
                    ):
                        calcTimeCharge(
                            "economy", startTime, endTime
                        )

    def setUp(self):
        self.rng = random.Random(60)
        self.startTime = datetime(2026, 12, 14, 9, 0)

    def testRandomValidPrices(self):
        cases = [
            ("economy", 3601, 7200, "8.00"),
            ("economy", 7201, 10800, "12.00"),
            ("economy", 25201, 86400, "32.00"),
            ("economy", 86401, 90000, "36.00"),
            ("economy", 172801, 176400, "68.00"),
            ("standard", 3601, 7200, "12.00"),
            ("standard", 25201, 86400, "48.00"),
            ("standard", 86401, 90000, "54.00"),
            ("premium", 3601, 7200, "20.00"),
            ("premium", 25201, 86400, "80.00"),
            ("premium", 86401, 90000, "90.00"),
            ("premium", 172801, 176400, "170.00")
        ]

        for category, minSecs, maxSecs, expected in cases:
            for sample in range(20):
                durationSecs = self.rng.randint(minSecs, maxSecs)
                endTime = self.startTime + timedelta(seconds=durationSecs)

                with self.subTest(
                    category=category,
                    durationSecs=durationSecs,
                    sample=sample
                ):
                    result = calcTimeCharge(
                        category, self.startTime, endTime
                    )

                    self.assertEqual(
                        result["timeCharge"], Decimal(expected)
                    )

    def testRandomShortBookings(self):
        for sample in range(20):
            durationSecs = self.rng.randint(1, 3599)
            endTime = self.startTime + timedelta(seconds=durationSecs)

            with self.subTest(durationSecs=durationSecs, sample=sample):
                with self.assertRaises(ValueError):
                    calcTimeCharge(
                        "economy", self.startTime, endTime
                    )

    def testRandomNonPositiveDurations(self):
        for sample in range(20):
            durationSecs = self.rng.randint(-86400, 0)
            endTime = self.startTime + timedelta(seconds=durationSecs)

            with self.subTest(durationSecs=durationSecs, sample=sample):
                with self.assertRaises(ValueError):
                    calcTimeCharge(
                        "economy", self.startTime, endTime
                    )

    def testRandomUnknownCategories(self):
        endTime = self.startTime + timedelta(hours=1)

        for sample in range(20):
            category = "unknown" + str(self.rng.randint(1000, 9999))

            with self.subTest(category=category, sample=sample):
                with self.assertRaises(ValueError):
                    calcTimeCharge(
                        category, self.startTime, endTime
                    )