import unittest
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from pricing import calcPromoDiscount, promoCodes


class promoConcolicTests(unittest.TestCase):

    def setUp(self):
        self.bookingDate = date(2026, 12, 18)

    def testC01PercentSeed(self):
        result = calcPromoDiscount("SAVE10", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "percent")
        self.assertEqual(result["discountAmt"], Decimal("10.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("90.00"))

    def testC02FlipDiscountType(self):
        result = calcPromoDiscount("SAVE5", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "fixed")
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testC03FlipMinimumCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Minimum time charge"
        ):
            calcPromoDiscount(
                "SAVE10", Decimal("19.99"), self.bookingDate
            )

    def testC04FlipExpiryDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has expired."
        ):
            calcPromoDiscount("SAVE10", 100, date(2027, 2, 1))

    def testC05FlipStartDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has not started."
        ):
            calcPromoDiscount("SAVE10", 100, date(2026, 11, 30))

    def testC06FlipActiveStatus(self):
        with patch.dict(promoCodes["SAVE10"], {"active": False}):
            with self.assertRaisesRegex(
                ValueError, "Promo code is inactive."
            ):
                calcPromoDiscount("SAVE10", 100, self.bookingDate)

    def testC07FlipBookingDateType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            calcPromoDiscount("SAVE10", 100, None)

    def testC08FlipDateWithoutTime(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            calcPromoDiscount(
                "SAVE10", 100, datetime(2026, 12, 18, 9, 0)
            )

    def testC09FlipNonNegativeCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcPromoDiscount("SAVE10", -1, self.bookingDate)

    def testC10FlipFiniteCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcPromoDiscount("SAVE10", float("inf"), self.bookingDate)

    def testC11FlipChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcPromoDiscount("SAVE10", None, self.bookingDate)

    def testC12FlipChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcPromoDiscount("SAVE10", True, self.bookingDate)

    def testC13FlipKnownCode(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown promo code."
        ):
            calcPromoDiscount("SAVE20", 100, self.bookingDate)

    def testC14FlipNonBlankCode(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code cannot be blank."
        ):
            calcPromoDiscount(" ", 100, self.bookingDate)

    def testC15FlipCodeType(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code must be text."
        ):
            calcPromoDiscount(123, 100, self.bookingDate)