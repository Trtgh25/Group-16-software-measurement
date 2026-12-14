import random
import unittest
from datetime import datetime, timedelta
from decimal import Decimal

from pricing import calcTimeCharge


class pricingRandomTests(unittest.TestCase):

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