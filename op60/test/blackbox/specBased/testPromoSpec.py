import unittest
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from pricing import calcMembershipDiscount, calcPromoDiscount, promoCodes


class promoSpecTests(unittest.TestCase):

    def setUp(self):
        self.bookingDate = date(2026, 12, 18)
        self.timeCharge = Decimal("100.00")

    def testPromoDiscounts(self):
        cases = [
            ("SAVE10", "100.00", "10.00", "90.00"),
            ("SAVE5", "100.00", "5.00", "95.00"),
            ("SAVE10", "20.00", "2.00", "18.00"),
            ("SAVE5", "20.00", "5.00", "15.00")
        ]

        for promoCode, timeCharge, expectedDiscount, expectedPrice in cases:
            with self.subTest(promoCode=promoCode, timeCharge=timeCharge):
                result = calcPromoDiscount(
                    promoCode, Decimal(timeCharge), self.bookingDate
                )
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(result["finalTimeCharge"], Decimal(expectedPrice))

    def testDiscountRounding(self):
        cases = [
            ("20.04", "2.00", "18.04"),
            ("20.05", "2.01", "18.04"),
            ("20.06", "2.01", "18.05")
        ]

        for timeCharge, expectedDiscount, expectedPrice in cases:
            with self.subTest(timeCharge=timeCharge):
                result = calcPromoDiscount(
                    "SAVE10", Decimal(timeCharge), self.bookingDate
                )
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(result["finalTimeCharge"], Decimal(expectedPrice))

    def testTimeChargeRounding(self):
        cases = [
            ("20.044", "20.04", "2.00", "18.04"),
            ("20.045", "20.05", "2.01", "18.04"),
            ("19.995", "20.00", "2.00", "18.00")
        ]

        for timeCharge, expectedCharge, expectedDiscount, expectedPrice in cases:
            with self.subTest(timeCharge=timeCharge):
                result = calcPromoDiscount(
                    "SAVE10", Decimal(timeCharge), self.bookingDate
                )
                self.assertEqual(result["timeCharge"], Decimal(expectedCharge))
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(result["finalTimeCharge"], Decimal(expectedPrice))

    def testValidDateBoundaries(self):
        for promoCode in ["SAVE10", "SAVE5"]:
            for bookingDate in [date(2026, 12, 1), date(2027, 1, 31)]:
                with self.subTest(promoCode=promoCode, bookingDate=bookingDate):
                    result = calcPromoDiscount(
                        promoCode, self.timeCharge, bookingDate
                    )
                    self.assertEqual(result["promoCode"], promoCode)
                    self.assertEqual(result["bookingDate"], bookingDate)

    def testDatesOutsideValidity(self):
        cases = [
            (date(2026, 11, 30), "Promo code has not started."),
            (date(2027, 2, 1), "Promo code has expired.")
        ]

        for promoCode in ["SAVE10", "SAVE5"]:
            for bookingDate, expectedError in cases:
                with self.subTest(promoCode=promoCode, bookingDate=bookingDate):
                    with self.assertRaisesRegex(ValueError, expectedError):
                        calcPromoDiscount(
                            promoCode, self.timeCharge, bookingDate
                        )

    def testInactiveCodes(self):
        for promoCode in ["SAVE10", "SAVE5"]:
            with self.subTest(promoCode=promoCode):
                with patch.dict(promoCodes[promoCode], {"active": False}):
                    with self.assertRaisesRegex(
                        ValueError, "Promo code is inactive."
                    ):
                        calcPromoDiscount(
                            promoCode, self.timeCharge, self.bookingDate
                        )

    def testPromoNormalisation(self):
        cases = [(" save10 ", "SAVE10"), ("Save5", "SAVE5")]

        for promoCode, expectedCode in cases:
            with self.subTest(promoCode=promoCode):
                result = calcPromoDiscount(
                    promoCode, self.timeCharge, self.bookingDate
                )
                self.assertEqual(result["promoCode"], expectedCode)

    def testNumericChargeTypes(self):
        for timeCharge in [100, 100.0, Decimal("100.00")]:
            with self.subTest(timeCharge=timeCharge):
                result = calcPromoDiscount(
                    "SAVE10", timeCharge, self.bookingDate
                )
                self.assertEqual(result["timeCharge"], Decimal("100.00"))
                self.assertEqual(result["discountAmt"], Decimal("10.00"))
                self.assertEqual(result["finalTimeCharge"], Decimal("90.00"))

    def testInvalidCodeTypes(self):
        for promoCode in [None, 42, 3.5, True, False, [], {}]:
            with self.subTest(promoCode=promoCode):
                with self.assertRaisesRegex(
                    ValueError, "Promo code must be text."
                ):
                    calcPromoDiscount(
                        promoCode, self.timeCharge, self.bookingDate
                    )

    def testBlankCodes(self):
        for promoCode in ["", " ", "\t", "\n"]:
            with self.subTest(promoCode=promoCode):
                with self.assertRaisesRegex(
                    ValueError, "Promo code cannot be blank."
                ):
                    calcPromoDiscount(
                        promoCode, self.timeCharge, self.bookingDate
                    )

    def testUnknownCodes(self):
        for promoCode in ["SAVE20", "BOGUS", "SAVE10,SAVE5"]:
            with self.subTest(promoCode=promoCode):
                with self.assertRaisesRegex(
                    ValueError, "Unknown promo code."
                ):
                    calcPromoDiscount(
                        promoCode, self.timeCharge, self.bookingDate
                    )

    def testInvalidChargeTypes(self):
        for timeCharge in [None, "100", True, False, [], {}]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaisesRegex(
                    ValueError, "Time charge must be a number."
                ):
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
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
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
                    )

    def testNegativeCharges(self):
        for timeCharge in [-1, -0.001, Decimal("-0.01")]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaisesRegex(
                    ValueError, "Time charge cannot be negative."
                ):
                    calcPromoDiscount(
                        "SAVE10", timeCharge, self.bookingDate
                    )

    def testBelowMinimumCharges(self):
        for promoCode in ["SAVE10", "SAVE5"]:
            for timeCharge in [0, 19, Decimal("19.99"), Decimal("19.994")]:
                with self.subTest(promoCode=promoCode, timeCharge=timeCharge):
                    with self.assertRaisesRegex(
                        ValueError, "Minimum time charge"
                    ):
                        calcPromoDiscount(
                            promoCode, timeCharge, self.bookingDate
                        )

    def testInvalidBookingDates(self):
        cases = [
            None, "2026-12-18", 42, True,
            datetime(2026, 12, 18, 9, 0)
        ]

        for bookingDate in cases:
            with self.subTest(bookingDate=bookingDate):
                with self.assertRaisesRegex(
                    ValueError, "Booking date must be a date without a time."
                ):
                    calcPromoDiscount(
                        "SAVE10", self.timeCharge, bookingDate
                    )

    def testChargeBreakdown(self):
        result = calcPromoDiscount(
            "SAVE10", self.timeCharge, self.bookingDate
        )

        self.assertEqual(result["promoCode"], "SAVE10")
        self.assertEqual(result["bookingDate"], self.bookingDate)
        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountType"], "percent")
        self.assertEqual(result["discountValue"], Decimal("10"))
        self.assertEqual(result["discountAmt"], Decimal("10.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("90.00"))
        self.assertIsInstance(result["discountAmt"], Decimal)
        self.assertIsInstance(result["finalTimeCharge"], Decimal)
        self.assertEqual(str(result["discountAmt"]), "10.00")
        self.assertEqual(str(result["finalTimeCharge"]), "90.00")

    def testMembershipStacking(self):
        cases = [
            ("basic", "SAVE10", "90.00"),
            ("silver", "SAVE10", "85.50"),
            ("gold", "SAVE10", "81.00"),
            ("silver", "SAVE5", "90.00")
        ]

        for membershipLevel, promoCode, expectedPrice in cases:
            with self.subTest(
                membershipLevel=membershipLevel, promoCode=promoCode
            ):
                membershipResult = calcMembershipDiscount(
                    membershipLevel, self.timeCharge
                )
                result = calcPromoDiscount(
                    promoCode,
                    membershipResult["finalTimeCharge"],
                    self.bookingDate
                )
                self.assertEqual(
                    result["finalTimeCharge"], Decimal(expectedPrice)
                )

    def testMinimumAfterMembership(self):
        membershipResult = calcMembershipDiscount(
            "gold", Decimal("20.00")
        )

        for promoCode in ["SAVE10", "SAVE5"]:
            with self.subTest(promoCode=promoCode):
                with self.assertRaisesRegex(
                    ValueError, "Minimum time charge"
                ):
                    calcPromoDiscount(
                        promoCode,
                        membershipResult["finalTimeCharge"],
                        self.bookingDate
                    )