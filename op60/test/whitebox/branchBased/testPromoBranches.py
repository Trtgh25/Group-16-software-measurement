import unittest
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from pricing import calcPromoDiscount, promoCodes


class promoBranchTests(unittest.TestCase):

    def setUp(self):
        self.bookingDate = date(2026, 12, 18)

    def testPercentDiscount(self):
        result = calcPromoDiscount("SAVE10", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "percent")
        self.assertEqual(result["discountAmt"], Decimal("10.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("90.00"))

    def testFixedDiscount(self):
        result = calcPromoDiscount("SAVE5", 100, self.bookingDate)

        self.assertEqual(result["discountType"], "fixed")
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testCodeType(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code must be text."
        ):
            calcPromoDiscount(123, 100, self.bookingDate)

    def testBlankCode(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code cannot be blank."
        ):
            calcPromoDiscount(" ", 100, self.bookingDate)

    def testUnknownCode(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown promo code."
        ):
            calcPromoDiscount("SAVE20", 100, self.bookingDate)

    def testChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcPromoDiscount("SAVE10", None, self.bookingDate)

    def testChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcPromoDiscount("SAVE10", True, self.bookingDate)

    def testChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcPromoDiscount("SAVE10", float("inf"), self.bookingDate)

    def testChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcPromoDiscount("SAVE10", -1, self.bookingDate)

    def testBookingDateType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            calcPromoDiscount("SAVE10", 100, None)

    def testBookingDateWithTime(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            calcPromoDiscount(
                "SAVE10", 100, datetime(2026, 12, 18, 9, 0)
            )

    def testInactiveCode(self):
        with patch.dict(promoCodes["SAVE10"], {"active": False}):
            with self.assertRaisesRegex(
                ValueError, "Promo code is inactive."
            ):
                calcPromoDiscount("SAVE10", 100, self.bookingDate)

    def testBeforeStartDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has not started."
        ):
            calcPromoDiscount("SAVE10", 100, date(2026, 11, 30))

    def testAfterExpiryDate(self):
        with self.assertRaisesRegex(
            ValueError, "Promo code has expired."
        ):
            calcPromoDiscount("SAVE10", 100, date(2027, 2, 1))

    def testBelowMinimumCharge(self):
        with self.assertRaisesRegex(
            ValueError, "Minimum time charge"
        ):
            calcPromoDiscount(
                "SAVE10", Decimal("19.99"), self.bookingDate
            )