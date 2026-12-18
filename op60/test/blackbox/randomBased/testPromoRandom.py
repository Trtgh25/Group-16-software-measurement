import random
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from pricing import calcPromoDiscount, promoCodes


class promoRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
        self.bookingDate = date(2026, 12, 18)
        self.startDate = date(2026, 12, 1)
        self.expiryDate = date(2027, 1, 31)

    def testRandomValidDiscounts(self):
        cases = [
            ("SAVE10", 10, 0),
            ("SAVE5", 0, 500)
        ]

        for promoCode, expectedPct, fixedPence in cases:
            for sample in range(80):
                chargePence = self.rng.randint(2000, 100000)
                timeCharge = Decimal(chargePence) / 100
                bookingDate = self.startDate + timedelta(
                    days=self.rng.randint(0, 61)
                )
                codeInput = self.rng.choice([
                    promoCode, promoCode.lower(), " " + promoCode + " "
                ])

                discountPence = (chargePence * expectedPct + 50) // 100
                discountPence += fixedPence
                expectedDiscount = Decimal(discountPence) / 100
                expectedPrice = Decimal(chargePence - discountPence) / 100

                with self.subTest(
                    promoCode=codeInput, sample=sample,
                    timeCharge=timeCharge, bookingDate=bookingDate
                ):
                    result = calcPromoDiscount(
                        codeInput, timeCharge, bookingDate
                    )
                    self.assertEqual(result["promoCode"], promoCode)
                    self.assertEqual(result["bookingDate"], bookingDate)
                    self.assertEqual(result["timeCharge"], timeCharge)
                    self.assertEqual(result["discountAmt"], expectedDiscount)
                    self.assertEqual(result["finalTimeCharge"], expectedPrice)

    def testRandomNonTextCodes(self):
        invalidCodes = [None, True, False, 42, 3.5, [], {}]

        for sample in range(20):
            promoCode = self.rng.choice(invalidCodes)

            with self.subTest(promoCode=promoCode, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Promo code must be text."
                ):
                    calcPromoDiscount(promoCode, 100, self.bookingDate)

    def testRandomBlankCodes(self):
        for sample in range(20):
            promoCode = self.rng.choice([" ", "\t", "\n"])
            promoCode *= self.rng.randint(0, 5)

            with self.subTest(promoCode=promoCode, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Promo code cannot be blank."
                ):
                    calcPromoDiscount(promoCode, 100, self.bookingDate)

    def testRandomUnknownCodes(self):
        for sample in range(20):
            promoCode = "UNKNOWN" + str(self.rng.randint(1000, 9999))

            with self.subTest(promoCode=promoCode, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Unknown promo code."
                ):
                    calcPromoDiscount(promoCode, 100, self.bookingDate)

    def testRandomWrongChargeTypes(self):
        invalidCharges = [None, "100", True, False, [], {}]

        for sample in range(20):
            timeCharge = self.rng.choice(invalidCharges)

            with self.subTest(timeCharge=timeCharge, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be a number."
                ):
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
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
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
                    )

    def testRandomNegativeCharges(self):
        for sample in range(20):
            timeCharge = -Decimal(self.rng.randint(1, 100000)) / 100

            with self.subTest(timeCharge=timeCharge, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Time charge cannot be negative."
                ):
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
                    )

    def testRandomBelowMinimumCharges(self):
        for sample in range(20):
            promoCode = self.rng.choice(["SAVE10", "SAVE5"])
            timeCharge = Decimal(self.rng.randint(0, 1999)) / 100

            with self.subTest(
                promoCode=promoCode, timeCharge=timeCharge, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Minimum time charge"
                ):
                    calcPromoDiscount(
                        promoCode, timeCharge, self.bookingDate
                    )

    def testRandomWrongDateTypes(self):
        invalidDates = [
            None, "2026-12-18", 42, True, [], {},
            datetime(2026, 12, 18, 9, 0)
        ]

        for sample in range(20):
            bookingDate = self.rng.choice(invalidDates)

            with self.subTest(bookingDate=bookingDate, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Booking date must be a date without a time."
                ):
                    calcPromoDiscount("SAVE10", 100, bookingDate)

    def testRandomInactiveCodes(self):
        for sample in range(20):
            promoCode = self.rng.choice(["SAVE10", "SAVE5"])
            timeCharge = Decimal(self.rng.randint(2000, 100000)) / 100

            with self.subTest(
                promoCode=promoCode, timeCharge=timeCharge, sample=sample
            ):
                with patch.dict(promoCodes[promoCode], {"active": False}):
                    with self.assertRaisesRegex(
                        ValueError, "Promo code is inactive."
                    ):
                        calcPromoDiscount(
                            promoCode, timeCharge, self.bookingDate
                        )

    def testRandomBeforeStartDates(self):
        for sample in range(20):
            promoCode = self.rng.choice(["SAVE10", "SAVE5"])
            bookingDate = self.startDate - timedelta(
                days=self.rng.randint(1, 365)
            )

            with self.subTest(
                promoCode=promoCode, bookingDate=bookingDate, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Promo code has not started."
                ):
                    calcPromoDiscount(promoCode, 100, bookingDate)

    def testRandomAfterExpiryDates(self):
        for sample in range(20):
            promoCode = self.rng.choice(["SAVE10", "SAVE5"])
            bookingDate = self.expiryDate + timedelta(
                days=self.rng.randint(1, 365)
            )

            with self.subTest(
                promoCode=promoCode, bookingDate=bookingDate, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Promo code has expired."
                ):
                    calcPromoDiscount(promoCode, 100, bookingDate)