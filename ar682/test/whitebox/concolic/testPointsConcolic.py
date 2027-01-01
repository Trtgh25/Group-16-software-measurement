# MD4 Penalty points and endorsements - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from drivers.points import checkPointsAndEndorsements


class pointsConcolicTests(unittest.TestCase):

    def result(self, age=30, points=2, endorsements=None, hasDvlaCode=True):
        if endorsements is None:
            endorsements = ["SP30"]
        return checkPointsAndEndorsements(age, points, endorsements, hasDvlaCode)

    # C01 seed: age 30, 2 points, SP30, DVLA code given
    # Path: age valid, V boolean, E a list, codes valid, V true, P valid,
    # no serious code, P < 9, not young with 7+, P <= 3
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "allCars")

    # C02 flip "P <= 3" -> P = 4
    def testC02FlipLowPoints(self):
        self.assertEqual(self.result(points=4)["result"], "normalCarsOnly")

    # C03 flip "not young with 7+" -> age 24 with 7 points
    def testC03FlipYoungRule(self):
        self.assertEqual(self.result(age=24, points=7)["result"], "rejected")

    # C04 flip "P < 9" -> P = 9
    def testC04FlipNinePoints(self):
        self.assertIn("9 or more", self.result(points=9)["reason"])

    # C05 flip "no serious code" -> DR10 added
    def testC05FlipSerious(self):
        self.assertIn(
            "Serious", self.result(endorsements=["SP30", "DR10"])["reason"]
        )

    # C06 flip "P valid" -> P = -1
    def testC06FlipPointsValid(self):
        self.assertIn("Penalty points", self.result(points=-1)["reason"])

    # C07 flip "V true" -> no DVLA code
    def testC07FlipDvla(self):
        self.assertIn("DVLA", self.result(hasDvlaCode=False)["reason"])

    # C08 flip "codes valid" -> a blank code
    def testC08FlipCodes(self):
        self.assertEqual(self.result(endorsements=[""])["result"], "invalid")

    # C09 flip "E a list" -> E as text
    def testC09FlipList(self):
        self.assertEqual(self.result(endorsements="SP30")["result"], "invalid")

    # C10 flip "V boolean" -> V as text
    def testC10FlipBoolean(self):
        self.assertEqual(self.result(hasDvlaCode="true")["result"], "invalid")

    # C11 flip "age valid" -> age 101
    def testC11FlipAge(self):
        self.assertEqual(self.result(age=101)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
