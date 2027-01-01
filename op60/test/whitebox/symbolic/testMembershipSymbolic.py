import unittest
from decimal import Decimal

from pricing import calcMembershipDiscount


class membershipSymbolicTests(unittest.TestCase):

    def testS01MembershipType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership level must be text."
        ):
            calcMembershipDiscount(123, 100)

    def testS02UnknownMembership(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership level."
        ):
            calcMembershipDiscount("platinum", 100)

    def testS03ChargeType(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be a number."
        ):
            calcMembershipDiscount("silver", None)

    def testS04ChargeNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge must be finite."
        ):
            calcMembershipDiscount("silver", float("inf"))

    def testS05ChargeNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Time charge cannot be negative."
        ):
            calcMembershipDiscount("silver", -1)

    def testS06ValidDiscount(self):
        result = calcMembershipDiscount("silver", 100)

        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountPct"], 5)
        self.assertEqual(result["discountAmt"], Decimal("5.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("95.00"))

    def testS07StatusType(self):
        with self.assertRaisesRegex(
            ValueError, "Membership status must be text."
        ):
            calcMembershipDiscount("silver", 100, None)

    def testS08UnknownStatus(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown membership status."
        ):
            calcMembershipDiscount("silver", 100, "expired")

    def testS09SuspendedMembership(self):
        result = calcMembershipDiscount("silver", 100, "suspended")

        self.assertEqual(result["timeCharge"], Decimal("100.00"))
        self.assertEqual(result["discountPct"], 0)
        self.assertEqual(result["discountAmt"], Decimal("0.00"))
        self.assertEqual(result["finalTimeCharge"], Decimal("100.00"))