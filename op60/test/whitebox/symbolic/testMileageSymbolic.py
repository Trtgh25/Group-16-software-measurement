import unittest
from decimal import Decimal

from pricing import calcMileageCharge


class mileageSymbolicTests(unittest.TestCase):

    def testS01CategoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Vehicle category must be text."
        ):
            calcMileageCharge(123, 1000, 1050)

    def testS02UnknownCategory(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown vehicle category."
        ):
            calcMileageCharge("luxury", 1000, 1050)

    def testS03StartType(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be a number."
        ):
            calcMileageCharge("economy", None, 1050)

    def testS04EndType(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be a number."
        ):
            calcMileageCharge("economy", 1000, None)

    def testS05StartNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage must be finite."
        ):
            calcMileageCharge("economy", float("inf"), 1050)

    def testS06EndNonFinite(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage must be finite."
        ):
            calcMileageCharge("economy", 1000, float("inf"))

    def testS07StartNegative(self):
        with self.assertRaisesRegex(
            ValueError, "Start mileage cannot be negative."
        ):
            calcMileageCharge("economy", -1, 1050)

    def testS08EndNegative(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be negative."
        ):
            calcMileageCharge("economy", 0, -1)

    def testS09ReversedReadings(self):
        with self.assertRaisesRegex(
            ValueError, "End mileage cannot be below start mileage."
        ):
            calcMileageCharge("economy", 1001, 1000)

    def testS10BelowAllowance(self):
        result = calcMileageCharge("economy", 1000, 1010)

        self.assertEqual(result["milesDriven"], Decimal("10"))
        self.assertEqual(result["chargedMiles"], Decimal("0"))
        self.assertEqual(result["mileageCharge"], Decimal("0.00"))

    def testS11AboveAllowance(self):
        result = calcMileageCharge("economy", 1000, 1050)

        self.assertEqual(result["milesDriven"], Decimal("50"))
        self.assertEqual(result["chargedMiles"], Decimal("30"))
        self.assertEqual(result["mileageCharge"], Decimal("6.00"))