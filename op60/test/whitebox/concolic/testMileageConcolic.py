import unittest
from decimal import Decimal

from pricing import calcMileageCharge


class mileageConcolicTests(unittest.TestCase):

    def testC01Seed(self):
        result = calcMileageCharge("economy", 1000, 1050)

        self.assertEqual(result["milesDriven"], Decimal("50"))
        self.assertEqual(result["chargedMiles"], Decimal("30"))
        self.assertEqual(result["mileageCharge"], Decimal("6.00"))

    def testC02FlipAllowance(self):
        result = calcMileageCharge("economy", 1000, 1010)

        self.assertEqual(result["milesDriven"], Decimal("10"))
        self.assertEqual(result["chargedMiles"], Decimal("0"))
        self.assertEqual(result["mileageCharge"], Decimal("0.00"))

    def testC03FlipReadingOrder(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be below start mileage."
        ):
            calcMileageCharge("economy", 1000, 999)

    def testC04FlipEndNonNegative(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be negative."
        ):
            calcMileageCharge("economy", 1000, -1)

    def testC05FlipStartNonNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage cannot be negative."
        ):
            calcMileageCharge("economy", -1, 1050)

    def testC06FlipEndFinite(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be finite."
        ):
            calcMileageCharge("economy", 1000, float("inf"))

    def testC07FlipStartFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be finite."
        ):
            calcMileageCharge("economy", float("inf"), 1050)

    def testC08FlipEndType(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be a number."
        ):
            calcMileageCharge("economy", 1000, None)

    def testC09FlipStartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be a number."
        ):
            calcMileageCharge("economy", None, 1050)

    def testC10FlipKnownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcMileageCharge("luxury", 1000, 1050)

    def testC11FlipCategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcMileageCharge(123, 1000, 1050)