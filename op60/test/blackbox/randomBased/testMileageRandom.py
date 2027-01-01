import random
import unittest
from decimal import Decimal

from pricing import calcMileageCharge


class mileageRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)

    def testRandomChargedMileage(self):
        cases = [
            ("economy", 21, "0.20"),
            ("economy", 50, "6.00"),
            ("economy", 120, "20.00"),
            ("standard", 21, "0.25"),
            ("standard", 50, "7.50"),
            ("standard", 120, "25.00"),
            ("premium", 21, "0.35"),
            ("premium", 50, "10.50"),
            ("premium", 120, "35.00")
        ]

        for carCategory, milesDriven, expected in cases:
            for sample in range(20):
                startMileage = Decimal(self.rng.randint(0, 1000000)) / 100
                endMileage = startMileage + milesDriven

                with self.subTest(
                    carCategory=carCategory, sample=sample,
                    startMileage=startMileage, milesDriven=milesDriven
                ):
                    result = calcMileageCharge(
                        carCategory, startMileage, endMileage
                    )
                    self.assertEqual(
                        result["milesDriven"], Decimal(milesDriven)
                    )
                    self.assertEqual(
                        result["mileageCharge"], Decimal(expected)
                    )

    def testRandomWithinAllowance(self):
        for sample in range(60):
            carCategory = self.rng.choice(
                ["economy", "standard", "premium"]
            )
            startMileage = Decimal(self.rng.randint(0, 1000000)) / 100
            milesDriven = Decimal(self.rng.randint(0, 2000)) / 100
            endMileage = startMileage + milesDriven

            with self.subTest(sample=sample, milesDriven=milesDriven):
                result = calcMileageCharge(
                    carCategory, startMileage, endMileage
                )
                self.assertEqual(result["milesDriven"], milesDriven)
                self.assertEqual(result["chargedMiles"], Decimal("0"))
                self.assertEqual(result["mileageCharge"], Decimal("0.00"))

    def testRandomNegativeReadings(self):
        for sample in range(20):
            negativeMileage = -Decimal(self.rng.randint(1, 100000)) / 100
            startMileage, endMileage = self.rng.choice([
                (negativeMileage, 1000),
                (1000, negativeMileage)
            ])

            with self.subTest(
                sample=sample, startMileage=startMileage,
                endMileage=endMileage
            ):
                with self.assertRaises(ValueError):
                    calcMileageCharge(
                        "economy", startMileage, endMileage
                    )

    def testRandomReversedReadings(self):
        for sample in range(20):
            startMileage = self.rng.randint(1, 1000000)
            endMileage = self.rng.randint(0, startMileage - 1)

            with self.subTest(
                sample=sample, startMileage=startMileage,
                endMileage=endMileage
            ):
                with self.assertRaises(ValueError):
                    calcMileageCharge(
                        "economy", startMileage, endMileage
                    )

    def testRandomUnknownCategories(self):
        for sample in range(20):
            carCategory = "unknown" + str(self.rng.randint(1000, 9999))

            with self.subTest(sample=sample, carCategory=carCategory):
                with self.assertRaises(ValueError):
                    calcMileageCharge(carCategory, 1000, 1050)

    def testRandomNonTextCategories(self):
        invalidCategories = [None, True, False, 42, 3.5, [], {}]

        for sample in range(20):
            carCategory = self.rng.choice(invalidCategories)

            with self.subTest(carCategory=carCategory, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Vehicle category must be text."
                ):
                    calcMileageCharge(carCategory, 1000, 1050)

    def testRandomInvalidStartTypes(self):
        invalidReadings = [None, True, False, "1000", [], {}]

        for sample in range(20):
            startMileage = self.rng.choice(invalidReadings)

            with self.subTest(startMileage=startMileage, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Start mileage must be a number."
                ):
                    calcMileageCharge("economy", startMileage, 1050)

    def testRandomInvalidEndTypes(self):
        invalidReadings = [None, True, False, "1050", [], {}]

        for sample in range(20):
            endMileage = self.rng.choice(invalidReadings)

            with self.subTest(endMileage=endMileage, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "End mileage must be a number."
                ):
                    calcMileageCharge("economy", 1000, endMileage)

    def testRandomNonFiniteStartReadings(self):
        invalidReadings = [
            float("nan"), float("inf"), float("-inf"),
            Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")
        ]

        for sample in range(20):
            startMileage = self.rng.choice(invalidReadings)

            with self.subTest(startMileage=startMileage, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "Start mileage must be finite."
                ):
                    calcMileageCharge("economy", startMileage, 1050)

    def testRandomNonFiniteEndReadings(self):
        invalidReadings = [
            float("nan"), float("inf"), float("-inf"),
            Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")
        ]

        for sample in range(20):
            endMileage = self.rng.choice(invalidReadings)

            with self.subTest(endMileage=endMileage, sample=sample):
                with self.assertRaisesRegex(
                    ValueError, "End mileage must be finite."
                ):
                    calcMileageCharge("economy", 1000, endMileage)