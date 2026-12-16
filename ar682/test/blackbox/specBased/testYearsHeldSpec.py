# MD3 Years licence held - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime

from drivers.yearsHeld import checkYearsHeld

TODAY = date(2026, 12, 16)


def yearsAgo(years, extraDays=0):
    return date(TODAY.year - years, TODAY.month, TODAY.day + extraDays)


class yearsHeldSpecTests(unittest.TestCase):

    # Partitions for drivers aged 21 to 24 (need 2+ years)
    def testYoungDriverPartitions(self):
        cases = [
            (yearsAgo(1), "rejected"),
            (yearsAgo(3), "allCars"),
        ]

        for issue, expected in cases:
            with self.subTest(issue=issue):
                result = checkYearsHeld(23, issue, "normal", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Boundary: exactly 2 years for a 22 year old, and one day short
    def testYoungDriverBoundary(self):
        cases = [
            (yearsAgo(2), "allCars"),
            (yearsAgo(2, extraDays=1), "rejected"),
        ]

        for issue, expected in cases:
            with self.subTest(issue=issue):
                result = checkYearsHeld(22, issue, "normal", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Age boundary 24/25 with a licence held for 1 year
    def testAgeBoundary(self):
        cases = [
            (24, "rejected"),
            (25, "normalCarsOnly"),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                result = checkYearsHeld(age, yearsAgo(1), "normal", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Partitions for drivers aged 25+ (need 1+ year, 2+ for all cars)
    def testOlderDriverPartitions(self):
        cases = [
            (yearsAgo(0), "rejected"),
            (yearsAgo(1), "normalCarsOnly"),
            (yearsAgo(5), "allCars"),
        ]

        for issue, expected in cases:
            with self.subTest(issue=issue):
                result = checkYearsHeld(40, issue, "normal", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Special vehicle partitions: under 2 years and 2+ years
    def testSpecialVehicle(self):
        cases = [
            (yearsAgo(1), "normalCarsOnly"),
            (yearsAgo(2), "allCars"),
        ]

        for issue, expected in cases:
            with self.subTest(issue=issue):
                result = checkYearsHeld(35, issue, "special", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Missing issue date: with and without a DVLA check code
    def testMissingIssueDate(self):
        cases = [
            (None, "rejected"),
            ("", "rejected"),
            ("   ", "rejected"),
            (12345, "rejected"),
            ("ABC123", "pending"),
        ]

        for code, expected in cases:
            with self.subTest(code=code):
                result = checkYearsHeld(30, None, "normal", TODAY, code)
                self.assertEqual(result["result"], expected)

    # Impossible dates: tomorrow, today, and before turning 17
    def testImpossibleDates(self):
        cases = [
            (date(2026, 12, 17), "rejected"),
            (TODAY, "rejected"),
            (yearsAgo(14), "rejected"),
            (yearsAgo(13), "allCars"),
        ]

        for issue, expected in cases:
            with self.subTest(issue=issue):
                result = checkYearsHeld(30, issue, "normal", TODAY, None)
                self.assertEqual(result["result"], expected)

    # Invalid partitions: bad age, bad today, bad category, bad issue date
    def testInvalidInputs(self):
        cases = [
            ("30", yearsAgo(5), "normal", TODAY),
            (True, yearsAgo(5), "normal", TODAY),
            (30, yearsAgo(5), "normal", None),
            (30, yearsAgo(5), "van", TODAY),
            (30, "2020-01-01", "normal", TODAY),
            (30, datetime(2020, 1, 1, 9, 0), "normal", TODAY),
            (30, yearsAgo(5), "normal", datetime(2026, 12, 16, 9, 0)),
            (-1, yearsAgo(5), "normal", TODAY),
            (101, yearsAgo(5), "normal", TODAY),
        ]

        for age, issue, category, today in cases:
            with self.subTest(age=age, issue=issue, category=category):
                result = checkYearsHeld(age, issue, category, today, None)
                self.assertEqual(result["result"], "invalid")


    # Age range boundaries: 100 is accepted, 101 is not
    def testAgeRangeBoundaries(self):
        cases = [
            (100, "allCars"),
            (101, "invalid"),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                result = checkYearsHeld(age, yearsAgo(5), "normal", TODAY, None)
                self.assertEqual(result["result"], expected)


if __name__ == "__main__":
    unittest.main()
