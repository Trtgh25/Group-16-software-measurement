import unittest
from decimal import Decimal

from pricing import calcMembershipDiscount


class membershipSpecTests(unittest.TestCase):

    def setUp(self):
        self.timeCharge = Decimal("100.00")

    def testMembershipRates(self):
        cases = [
            ("basic", 0, "0.00", "100.00"),
            ("silver", 5, "5.00", "95.00"),
            ("gold", 10, "10.00", "90.00")
        ]

        for membershipLevel, expectedPct, expectedDiscount, expectedPrice in cases:
            with self.subTest(membershipLevel=membershipLevel):
                result = calcMembershipDiscount(membershipLevel, self.timeCharge)
                self.assertEqual(result["discountPct"], expectedPct)
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(
                    result["finalTimeCharge"], Decimal(expectedPrice)
                )

    def testZeroCharge(self):
        for membershipLevel in ["basic", "silver", "gold"]:
            with self.subTest(membershipLevel=membershipLevel):
                result = calcMembershipDiscount(membershipLevel, 0)
                self.assertEqual(result["timeCharge"], Decimal("0.00"))
                self.assertEqual(result["discountAmt"], Decimal("0.00"))
                self.assertEqual(result["finalTimeCharge"], Decimal("0.00"))

    def testDiscountRounding(self):
        cases = [
            ("silver", "10.09", "0.50", "9.59"),
            ("silver", "10.10", "0.51", "9.59"),
            ("silver", "10.11", "0.51", "9.60"),
            ("gold", "0.04", "0.00", "0.04"),
            ("gold", "0.05", "0.01", "0.04"),
            ("gold", "0.06", "0.01", "0.05")
        ]

        for membershipLevel, timeCharge, expectedDiscount, expectedPrice in cases:
            with self.subTest(membershipLevel=membershipLevel, timeCharge=timeCharge):
                result = calcMembershipDiscount(membershipLevel, Decimal(timeCharge))
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(
                    result["finalTimeCharge"], Decimal(expectedPrice)
                )

    def testTimeChargeRounding(self):
        cases = [
            ("10.094", "10.09", "0.50", "9.59"),
            ("10.095", "10.10", "0.51", "9.59")
        ]

        for timeCharge, expectedCharge, expectedDiscount, expectedPrice in cases:
            with self.subTest(timeCharge=timeCharge):
                result = calcMembershipDiscount("silver", Decimal(timeCharge))
                self.assertEqual(result["timeCharge"], Decimal(expectedCharge))
                self.assertEqual(result["discountAmt"], Decimal(expectedDiscount))
                self.assertEqual(
                    result["finalTimeCharge"], Decimal(expectedPrice)
                )

    def testChargeBreakdown(self):
        result = calcMembershipDiscount("silver", self.timeCharge)

        self.assertEqual(result["membershipLevel"], "silver")
        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountPct"], 5)
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))
        self.assertIsInstance(result["discountAmt"], Decimal)
        self.assertIsInstance(result["finalTimeCharge"], Decimal)
        self.assertEqual(str(result["discountAmt"]), "5.00")
        self.assertEqual(str(result["finalTimeCharge"]), "95.00")

    def testMembershipNormalisation(self):
        result = calcMembershipDiscount(" Silver ", self.timeCharge)

        self.assertEqual(result["membershipLevel"], "silver")
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testNumericChargeTypes(self):
        for timeCharge in [100, 100.0, Decimal("100.00")]:
            with self.subTest(timeCharge=timeCharge):
                result = calcMembershipDiscount("silver", timeCharge)
                self.assertEqual(result["timeCharge"], Decimal("100.00"))
                self.assertEqual(result["discountAmt"], Decimal("5.00"))
                self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testInvalidMembershipLevels(self):
        for membershipLevel in ["", "platinum", None, 42, True, []]:
            with self.subTest(membershipLevel=membershipLevel):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount(membershipLevel, self.timeCharge)

    def testInvalidChargeTypes(self):
        for timeCharge in [None, "100", True, False, [], {}]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount("silver", timeCharge)

    def testNonFiniteCharges(self):
        cases = [
            float("nan"),
            float("inf"),
            float("-inf"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity")
        ]

        for timeCharge in cases:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount("silver", timeCharge)

    def testNegativeCharges(self):
        for timeCharge in [-1, -0.001, Decimal("-0.01")]:
            with self.subTest(timeCharge=timeCharge):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount("silver", timeCharge)

    def testActiveMembershipStatus(self):
        for membershipLevel in ["basic", "silver", "gold"]:
            for membershipStatus in ["active", " ACTIVE "]:
                with self.subTest(
                    membershipLevel=membershipLevel,
                    membershipStatus=membershipStatus
                ):
                    result = calcMembershipDiscount(
                        membershipLevel, self.timeCharge, membershipStatus
                    )
                    expected = calcMembershipDiscount(
                        membershipLevel, self.timeCharge
                    )
                    self.assertEqual(result, expected)

    def testSuspendedMembershipStatus(self):
        for membershipLevel in ["basic", "silver", "gold"]:
            for membershipStatus in ["suspended", " SUSPENDED "]:
                with self.subTest(
                    membershipLevel=membershipLevel,
                    membershipStatus=membershipStatus
                ):
                    result = calcMembershipDiscount(
                        membershipLevel, self.timeCharge, membershipStatus
                    )
                    self.assertEqual(result["discountPct"], 0)
                    self.assertEqual(result["discountAmt"], Decimal("0.00"))
                    self.assertEqual(
                        result["finalTimeCharge"], self.timeCharge
                    )

    def testSuspendedChargeRounding(self):
        cases = [
            ("0.00", "0.00"),
            ("10.095", "10.10")
        ]

        for timeCharge, expectedPrice in cases:
            with self.subTest(timeCharge=timeCharge):
                result = calcMembershipDiscount(
                    "gold", Decimal(timeCharge), "suspended"
                )
                self.assertEqual(
                    result["timeCharge"], Decimal(expectedPrice)
                )
                self.assertEqual(result["discountPct"], 0)
                self.assertEqual(result["discountAmt"], Decimal("0.00"))
                self.assertEqual(
                    result["finalTimeCharge"], Decimal(expectedPrice)
                )

    def testInvalidMembershipStatusTypes(self):
        for membershipStatus in [None, 42, True, [], {}]:
            with self.subTest(membershipStatus=membershipStatus):
                with self.assertRaisesRegex(
                    ValueError, "Membership status must be text."
                ):
                    calcMembershipDiscount(
                        "silver", self.timeCharge, membershipStatus
                    )

    def testUnknownMembershipStatuses(self):
        for membershipStatus in ["", " ", "expired", "cancelled"]:
            with self.subTest(membershipStatus=membershipStatus):
                with self.assertRaisesRegex(
                    ValueError, "Unknown membership status."
                ):
                    calcMembershipDiscount(
                        "silver", self.timeCharge, membershipStatus
                    )