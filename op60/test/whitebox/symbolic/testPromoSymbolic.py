import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from pricing import calcPromoDiscount, promoCodes


class promoSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.bookingDate = date(2026, 12, 18)

    def testS01CodeType(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code must be text."
        ):
            calcPromoDiscount(123, 100, self.bookingDate)

    def testS02BlankCode(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code cannot be blank."
        ):
            calcPromoDiscount(" ", 100, self.bookingDate)

    def testS03UnknownCode(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown promo code."
        ):
            calcPromoDiscount("SAVE20", 100, self.bookingDate)

    def testS04ChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcPromoDiscount("SAVE10", None, self.bookingDate)

    def testS05ChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcPromoDiscount("SAVE10", float("inf"), self.bookingDate)

    def testS06ChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcPromoDiscount("SAVE10", -1, self.bookingDate)

    def testS07BookingDateType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            calcPromoDiscount("SAVE10", 100, None)

    def testS08InactiveCode(self):
        with patch.dict(promoCodes["SAVE10"], {"active": False}):
            with self.assertRaisesRegex(
                ValueError, "Promo code is inactive."
            ):
                calcPromoDiscount("SAVE10", 100, self.bookingDate)

    def testS09BeforeStartDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has not started."
        ):
            calcPromoDiscount("SAVE10", 100, date(2026, 11, 30))

    def testS10AfterExpiryDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has expired."
        ):
            calcPromoDiscount("SAVE10", 100, date(2027, 2, 1))

    def testS11BelowMinimumCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Minimum time charge"
        ):
            calcPromoDiscount(
                "SAVE10", Decimal("19.99"), self.bookingDate
            )

    def testS12PercentDiscount(self):
        result = calcPromoDiscount("SAVE10", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "percent")
        self.assertEqual(result["discountAmt"], Decimal("10.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("90.00"))

    def testS13FixedDiscount(self):
        result = calcPromoDiscount("SAVE5", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "fixed")
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))