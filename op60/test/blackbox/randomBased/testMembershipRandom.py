import random
import unittest
from decimal import Decimal

from pricing import calcMembershipDiscount

class membershipRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)

    def testRandomValidCharges(self):
        cases = [
            ("basic", 0),
            ("silver", 5),
            ("gold", 10)
        ]

        for membershipLevel, expectedPct in cases:
            for sample in range(80):
                chargePence = self.rng.randint(0, 100000)
                timeCharge = Decimal(chargePence) / 100

                discountPence = (chargePence * expectedPct + 50) // 100
                expectedDiscount = Decimal(discountPence) / 100
                expectedPrice = Decimal(chargePence - discountPence) / 100

                with self.subTest(
                    membershipLevel=membershipLevel,
                    sample=sample, timeCharge=timeCharge
                ):
                    result = calcMembershipDiscount(membershipLevel, timeCharge)
                    self.assertEqual(result["timeCharge"], timeCharge)
                    self.assertEqual(result["discountPct"], expectedPct)
                    self.assertEqual(result["discountAmt"], expectedDiscount)
                    self.assertEqual(result["finalTimeCharge"], expectedPrice)

    def testRandomNegativeCharges(self):
        for sample in range(20):
            timeCharge = -Decimal(self.rng.randint(1, 100000)) / 100

            with self.subTest(sample=sample, timeCharge=timeCharge):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount("silver", timeCharge)

    def testRandomUnknownMemberships(self):
        for sample in range(20):
            membershipLevel = "unknown" + str(self.rng.randint(1000, 9999))

            with self.subTest(sample=sample, membershipLevel=membershipLevel):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount(membershipLevel, 100)

    def testRandomWrongTypes(self):
        for sample in range(20):
            timeCharge = self.rng.choice([
                None,
                str(self.rng.randint(0, 1000)),
                self.rng.choice([True, False]),
                [self.rng.randint(0, 1000)],
                {}
            ])

            with self.subTest(sample=sample, timeCharge=timeCharge):
                with self.assertRaises(ValueError):
                    calcMembershipDiscount("silver", timeCharge)

    def testRandomNonTextMemberships(self):
        invalidLevels = [None, True, False, 42, 3.5, [], {}]

        for sample in range(20):
            membershipLevel = self.rng.choice(invalidLevels)

            with self.subTest(
                membershipLevel=membershipLevel, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Membership level must be text."
                ):
                    calcMembershipDiscount(membershipLevel, 100)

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
                    calcMembershipDiscount("silver", timeCharge)

    def testRandomSuspendedMemberships(self):
        for membershipLevel in ["basic", "silver", "gold"]:
            for sample in range(20):
                timeCharge = Decimal(self.rng.randint(0, 100000)) / 100

                with self.subTest(
                    membershipLevel=membershipLevel,
                    sample=sample,
                    timeCharge=timeCharge
                ):
                    result = calcMembershipDiscount(
                        membershipLevel, timeCharge, "suspended"
                    )
                    self.assertEqual(result["timeCharge"], timeCharge)
                    self.assertEqual(result["discountPct"], 0)
                    self.assertEqual(result["discountAmt"], Decimal("0.00"))
                    self.assertEqual(result["finalTimeCharge"], timeCharge)

    def testRandomNonTextStatuses(self):
        invalidStatuses = [None, True, False, 42, 3.5, [], {}]

        for sample in range(20):
            membershipStatus = self.rng.choice(invalidStatuses)
            timeCharge = Decimal(self.rng.randint(0, 100000)) / 100

            with self.subTest(
                membershipStatus=membershipStatus, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Membership status must be text."
                ):
                    calcMembershipDiscount(
                        "silver", timeCharge, membershipStatus
                    )

    def testRandomUnknownStatuses(self):
        for sample in range(20):
            membershipStatus = "unknown" + str(self.rng.randint(1000, 9999))
            timeCharge = Decimal(self.rng.randint(0, 100000)) / 100

            with self.subTest(
                membershipStatus=membershipStatus, sample=sample
            ):
                with self.assertRaisesRegex(
                    ValueError, "Unknown membership status."
                ):
                    calcMembershipDiscount(
                        "silver", timeCharge, membershipStatus
                    )