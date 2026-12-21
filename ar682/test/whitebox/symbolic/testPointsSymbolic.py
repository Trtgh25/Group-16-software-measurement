# MD4 Penalty points and endorsements - symbolic execution testing
# Symbolic inputs: A age, P points, E endorsement codes, V has DVLA code.
# Each test covers one feasible path through the symbolic execution tree,
# with its path condition written above it.

import unittest

from drivers.points import checkPointsAndEndorsements


class pointsSymbolicTests(unittest.TestCase):

    def result(self, age=30, points=0, endorsements=(), hasDvlaCode=True):
        if isinstance(endorsements, tuple):
            endorsements = list(endorsements)
        return checkPointsAndEndorsements(age, points, endorsements, hasDvlaCode)

    # Path 1: A not a whole number from 0 to 100
    def testP1BadAge(self):
        self.assertEqual(self.result(age=20.5)["result"], "invalid")

    # Path 2: A valid AND V not True/False
    def testP2DvlaNotBoolean(self):
        self.assertEqual(self.result(hasDvlaCode=1)["result"], "invalid")

    # Path 3: V boolean AND E not a list
    def testP3EndorsementsNotList(self):
        self.assertEqual(self.result(endorsements="DR10")["result"], "invalid")

    # Path 4: E a list AND some code not non-blank text
    def testP4BadCode(self):
        self.assertEqual(self.result(endorsements=("SP30", 5))["result"], "invalid")

    # Path 5: codes valid AND V false
    def testP5NoDvla(self):
        self.assertEqual(self.result(hasDvlaCode=False)["result"], "rejected")

    # Path 6: V true AND P not a whole number >= 0
    def testP6BadPoints(self):
        self.assertIn("Penalty points", self.result(points="x")["reason"])

    # Path 7: P valid AND some code is DR*, DD* or IN10
    def testP7Serious(self):
        self.assertIn("Serious", self.result(endorsements=("IN10",))["reason"])

    # Path 8: no serious code AND P >= 9
    def testP8NinePlus(self):
        self.assertIn("9 or more", self.result(points=11)["reason"])

    # Path 9: P < 9 AND A < 25 AND P >= 7
    def testP9YoungSevenPlus(self):
        self.assertIn("under 25", self.result(age=21, points=8)["reason"])

    # Path 10: not (A < 25 AND P >= 7) AND P <= 3
    def testP10AllCars(self):
        self.assertEqual(self.result(points=3)["result"], "allCars")

    # Path 11: not (A < 25 AND P >= 7) AND 4 <= P <= 8
    def testP11NormalCarsOnly(self):
        self.assertEqual(self.result(points=8)["result"], "normalCarsOnly")
        self.assertEqual(self.result(age=22, points=5)["result"], "normalCarsOnly")


if __name__ == "__main__":
    unittest.main()
