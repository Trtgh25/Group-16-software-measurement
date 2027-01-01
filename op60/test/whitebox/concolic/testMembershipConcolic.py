import unittest
from decimal import Decimal

from pricing import calcMembershipDiscount


class membershipConcolicTests(unittest.TestCase):

    def testC01Seed(self):
        result = calcMembershipDiscount("silver", 100)

        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountPct"], 5)
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testC02FlipNonNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcMembershipDiscount("silver", -1)

    def testC03FlipFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcMembershipDiscount("silver", float("inf"))

    def testC04FlipChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcMembershipDiscount("silver", None)

    def testC05FlipChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcMembershipDiscount("silver", True)

    def testC06FlipKnownMembership(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership level."
        ):
            calcMembershipDiscount("platinum", 100)

    def testC07FlipMembershipType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership level must be text."
        ):
            calcMembershipDiscount(123, 100)

    def testC08FlipStatusType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership status must be text."
        ):
            calcMembershipDiscount("silver", 100, None)

    def testC09FlipKnownStatus(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership status."
        ):
            calcMembershipDiscount("silver", 100, "expired")

    def testC10FlipSuspendedStatus(self):
        result = calcMembershipDiscount("silver", 100, "suspended")

        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountPct"], 0)
        self.assertEqual(result["discountAmt"], Decimal("0.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("100.00"))