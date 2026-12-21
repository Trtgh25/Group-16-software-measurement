# MD4 Penalty points and endorsements - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from drivers.points import checkPointsAndEndorsements


def check(age=30, points=0, endorsements=(), hasDvlaCode=True):
    return checkPointsAndEndorsements(age, points, list(endorsements), hasDvlaCode)


class pointsSpecTests(unittest.TestCase):

    # Point bands for a driver aged 25+: 0-3 all, 4-8 normal, 9+ rejected
    def testPointBoundariesOlderDriver(self):
        cases = [
            (0, "allCars"),
            (3, "allCars"),
            (4, "normalCarsOnly"),
            (8, "normalCarsOnly"),
            (9, "rejected"),
            (12, "rejected"),
        ]

        for points, expected in cases:
            with self.subTest(points=points):
                self.assertEqual(check(points=points)["result"], expected)

    # Point bands for a driver aged 21-24: 7+ rejected
    def testPointBoundariesYoungDriver(self):
        cases = [
            (3, "allCars"),
            (4, "normalCarsOnly"),
            (6, "normalCarsOnly"),
            (7, "rejected"),
            (8, "rejected"),
        ]

        for points, expected in cases:
            with self.subTest(points=points):
                self.assertEqual(check(age=22, points=points)["result"], expected)

    # Age boundary 24/25 with 7 points
    def testAgeBoundary(self):
        cases = [
            (24, "rejected"),
            (25, "normalCarsOnly"),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                self.assertEqual(check(age=age, points=7)["result"], expected)

    # Serious endorsements are rejected whatever the points
    def testSeriousEndorsements(self):
        for code in ("DR10", "DR20", "DD40", "IN10", " dr10 "):
            with self.subTest(code=code):
                result = check(points=0, endorsements=[code])
                self.assertEqual(result["result"], "rejected")

    # SP and CD codes only count towards points
    def testMinorEndorsements(self):
        for code in ("SP30", "CD10", "sp50"):
            with self.subTest(code=code):
                result = check(points=3, endorsements=[code])
                self.assertEqual(result["result"], "allCars")

    # No DVLA check code or printed record
    def testNoDvlaCode(self):
        self.assertEqual(check(hasDvlaCode=False)["result"], "rejected")

    # Invalid points: negative, not a number, decimal, true/false
    def testInvalidPoints(self):
        for points in (-1, "3", 3.5, None, True):
            with self.subTest(points=points):
                self.assertEqual(check(points=points)["result"], "rejected")

    # Invalid inputs: age, DVLA answer, endorsements list and codes
    def testInvalidInputs(self):
        cases = [
            {"age": "30"},
            {"age": -1},
            {"age": 101},
            {"age": True},
            {"hasDvlaCode": "yes"},
            {"hasDvlaCode": None},
        ]

        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(check(**change)["result"], "invalid")

    # Endorsements must be a list of non-blank text codes
    def testInvalidEndorsements(self):
        bad = ["SP30", "DR10", None, 42]
        self.assertEqual(
            checkPointsAndEndorsements(30, 0, "SP30", True)["result"], "invalid"
        )
        self.assertEqual(
            checkPointsAndEndorsements(30, 0, None, True)["result"], "invalid"
        )
        for code in ("", "  ", 42, None):
            with self.subTest(code=code):
                self.assertEqual(check(endorsements=[code])["result"], "invalid")
        self.assertEqual(check(endorsements=bad)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
