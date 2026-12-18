import unittest
from decimal import Decimal

from pricing import calcMileageCharge


class mileageBranchTests(unittest.TestCase):

    def testAboveAllowance(self):
        result = calcMileageCharge("economy", 1000, 1050)
        self.assertEqual(result["chargedMiles"], Decimal("30"))
        self.assertEqual(result["mileageCharge"], Decimal("6.00"))

    def testBelowAllowance(self):
        result = calcMileageCharge("economy", 1000, 1010)
        self.assertEqual(result["chargedMiles"], Decimal("0"))
        self.assertEqual(result["mileageCharge"], Decimal("0.00"))

    def testCategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcMileageCharge(123, 1000, 1050)

    def testUnknownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcMileageCharge("luxury", 1000, 1050)

    def testStartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be a number."
        ):
            calcMileageCharge("economy", None, 1050)

    def testStartBool(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be a number."
        ):
            calcMileageCharge("economy", True, 1050)

    def testEndType(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be a number."
        ):
            calcMileageCharge("economy", 1000, None)

    def testEndBool(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be a number."
        ):
            calcMileageCharge("economy", 1000, True)

    def testStartNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be finite."
        ):
            calcMileageCharge("economy", float("inf"), 1050)

    def testEndNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be finite."
        ):
            calcMileageCharge("economy", 1000, float("nan"))

    def testStartNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage cannot be negative."
        ):
            calcMileageCharge("economy", -1, 1050)

    def testEndNegative(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be negative."
        ):
            calcMileageCharge("economy", 0, -1)

    def testEndBelowStart(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be below start mileage."
        ):
            calcMileageCharge("economy", 1001, 1000)