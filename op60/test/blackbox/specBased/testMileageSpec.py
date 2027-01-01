import unittest
from decimal import Decimal

from pricing import calcMileageCharge


class mileageSpecTests(unittest.TestCase):

    def setUp(self):
        self.startMileage = 1000

    def testVehicleRates(self):
        cases = [
            ("economy", "6.00"),
            ("standard", "7.50"),
            ("premium", "10.50")
        ]

        for category, expected in cases:
            with self.subTest(category=category):
                endMileage = self.startMileage + 50
                result = calcMileageCharge(category, self.startMileage, endMileage)
                self.assertEqual(result["mileageCharge"], Decimal(expected))

    def testIncludedMileage(self):
        cases = [
            (1019, "0", "0.00"),
            (1020, "0", "0.00"),
            (1020.01, "0.01", "0.00"),
            (1021, "1", "0.20")
        ]

        for endMileage, expectedMiles, expectedPrice in cases:
            with self.subTest(endMileage=endMileage):
                result = calcMileageCharge("economy", self.startMileage, endMileage)
                self.assertEqual(result["chargedMiles"], Decimal(expectedMiles))
                self.assertEqual(
                    result["mileageCharge"], Decimal(expectedPrice)
                )

    def testMileageReadings(self):
        cases = [
            (0, 0, "0", "0", "0.00"),
            (1000, 1000, "0", "0", "0.00"),
            (1000, 1021.5, "21.5", "1.5", "0.30"),
            (1000.25, 1021.75, "21.5", "1.5", "0.30"),
            (1000.5, 1020.5, "20", "0", "0.00")
        ]

        for startMileage, endMileage, expectedDistance, expectedMiles, expectedPrice in cases:
            with self.subTest(startMileage=startMileage, endMileage=endMileage):
                result = calcMileageCharge("economy", startMileage, endMileage)
                self.assertEqual(result["milesDriven"], Decimal(expectedDistance))
                self.assertEqual(result["chargedMiles"], Decimal(expectedMiles))
                self.assertEqual(
                    result["mileageCharge"], Decimal(expectedPrice)
                )

    def testPennyRounding(self):
        cases = [
            ("1020.024", "0.00"),
            ("1020.025", "0.01"),
            ("1020.074", "0.01"),
            ("1020.075", "0.02")
        ]

        for endMileage, expected in cases:
            with self.subTest(endMileage=endMileage):
                result = calcMileageCharge(
                    "economy", Decimal(self.startMileage), Decimal(endMileage)
                )
                self.assertEqual(result["mileageCharge"], Decimal(expected))

    def testChargeBreakdown(self):
        endMileage = self.startMileage + 50
        result = calcMileageCharge("standard", self.startMileage, endMileage)

        self.assertEqual(result["carCategory"], "standard")
        self.assertEqual(result["milesDriven"], Decimal("50"))
        self.assertEqual(result["includedMiles"], Decimal("20"))
        self.assertEqual(result["chargedMiles"], Decimal("30"))
        self.assertEqual(result["mileageCharge"], Decimal("7.50"))
        self.assertIsInstance(result["mileageCharge"], Decimal)
        self.assertEqual(str(result["mileageCharge"]), "7.50")

    def testCategoryNormalisation(self):
        endMileage = self.startMileage + 50
        result = calcMileageCharge(" Standard ", self.startMileage, endMileage)

        self.assertEqual(result["carCategory"], "standard")
        self.assertEqual(result["mileageCharge"], Decimal("7.50"))

    def testNumericReadingTypes(self):
        cases = [
            (1000, 1021),
            (1000.0, 1021.0),
            (Decimal("1000"), Decimal("1021")),
            (1000, Decimal("1021"))
        ]

        for startMileage, endMileage in cases:
            with self.subTest(startMileage=startMileage, endMileage=endMileage):
                result = calcMileageCharge("economy", startMileage, endMileage)
                self.assertEqual(result["mileageCharge"], Decimal("0.20"))

    def testInvalidCategories(self):
        endMileage = self.startMileage + 50

        for category in [None, 42, True, [], "", "luxury"]:
            with self.subTest(category=category):
                with self.assertRaises(ValueError):
                    calcMileageCharge(category, self.startMileage, endMileage)

    def testInvalidStartReadings(self):
        endMileage = self.startMileage + 50

        for startMileage in [None, "1000", True, False, [], {}]:
            with self.subTest(startMileage=startMileage):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", startMileage, endMileage)

    def testInvalidEndReadings(self):
        for endMileage in [None, "1050", True, False, [], {}]:
            with self.subTest(endMileage=endMileage):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", self.startMileage, endMileage)

    def testNonFiniteReadings(self):
        cases = [
            float("nan"),
            float("inf"),
            float("-inf"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity")
        ]

        for reading in cases:
            with self.subTest(position="start", reading=reading):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", reading, 1050)

            with self.subTest(position="end", reading=reading):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", self.startMileage, reading)

    def testNegativeReadings(self):
        cases = [
            (-1, 1050),
            (0, -1),
            (-2, -1)
        ]

        for startMileage, endMileage in cases:
            with self.subTest(startMileage=startMileage, endMileage=endMileage):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", startMileage, endMileage)

    def testEndCannotBeBelowStart(self):
        cases = [
            (1001, 1000),
            (1000.5, 1000.25)
        ]

        for startMileage, endMileage in cases:
            with self.subTest(startMileage=startMileage, endMileage=endMileage):
                with self.assertRaises(ValueError):
                    calcMileageCharge("economy", startMileage, endMileage)