import unittest
from decimal import Decimal

from pricing import calcMembershipDiscount


class membershipBranchTests(unittest.TestCase):

    def testValidDiscount(self):
        result = calcMembershipDiscount("silver", 100)

        self.assertEqual(result["discountPct"], 5)
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testMembershipType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership level must be text."
        ):
            calcMembershipDiscount(123, 100)

    def testUnknownMembership(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership level."
        ):
            calcMembershipDiscount("platinum", 100)

    def testChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcMembershipDiscount("silver", None)

    def testChargeBool(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcMembershipDiscount("silver", True)

    def testChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcMembershipDiscount("silver", float("inf"))

    def testChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcMembershipDiscount("silver", -1)

    def testMembershipStatusType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership status must be text."
        ):
            calcMembershipDiscount("silver", 100, None)

    def testUnknownMembershipStatus(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership status."
        ):
            calcMembershipDiscount("silver", 100, "expired")

    def testSuspendedMembership(self):
        result = calcMembershipDiscount("silver", 100, "suspended")

        self.assertEqual(result["discountPct"], 0)
        self.assertEqual(result["discountAmt"], Decimal("0.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("100.00"))