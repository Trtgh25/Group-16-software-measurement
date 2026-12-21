# MD4 Penalty points and endorsements - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from drivers.points import checkPointsAndEndorsements


class pointsBranchTests(unittest.TestCase):

    def reason(self, age=30, points=0, endorsements=None, hasDvlaCode=True):
        if endorsements is None:
            endorsements = []
        return checkPointsAndEndorsements(
            age, points, endorsements, hasDvlaCode
        )["reason"]

    # Branch 1 true: age is not a whole number in range
    def testBadAge(self):
        self.assertEqual(
            self.reason(age=150), "Age must be a whole number from 0 to 100."
        )

    # Branch 2 true: DVLA answer is not True or False
    def testDvlaNotBoolean(self):
        self.assertEqual(
            self.reason(hasDvlaCode="no"),
            "DVLA check code answer must be yes or no.",
        )

    # Branch 3 true: endorsements is not a list
    def testEndorsementsNotList(self):
        self.assertEqual(
            self.reason(endorsements="SP30"),
            "Endorsements must be a list of codes.",
        )

    # Branch 4 true: an endorsement code is blank
    def testBlankCode(self):
        self.assertEqual(
            self.reason(endorsements=[" "]),
            "Each endorsement must be a code such as SP30.",
        )

    # Branch 5 true: no DVLA check code
    def testNoDvlaCode(self):
        self.assertEqual(
            self.reason(hasDvlaCode=False),
            "A DVLA check code or printed record is needed.",
        )

    # Branch 6 true: points negative
    def testNegativePoints(self):
        self.assertEqual(
            self.reason(points=-2),
            "Penalty points must be a whole number of 0 or more.",
        )

    # Branch 7 true: serious endorsement
    def testSeriousEndorsement(self):
        self.assertEqual(
            self.reason(endorsements=["DD40"]),
            "Serious endorsement (DR, DD or IN10) on the licence.",
        )

    # Branch 8 true: 9 or more points
    def testNinePoints(self):
        self.assertEqual(self.reason(points=9), "9 or more penalty points.")

    # Branch 9 true: under 25 with 7 or more points
    def testYoungSevenPoints(self):
        self.assertEqual(
            self.reason(age=23, points=7),
            "Drivers aged under 25 cannot have 7 or more points.",
        )

    # Branch 10 true: 0 to 3 points
    def testLowPoints(self):
        self.assertEqual(
            self.reason(points=2, endorsements=["SP30"]),
            "Points and endorsements allow all cars.",
        )

    # Branch 10 false: 4 to 8 points
    def testMediumPoints(self):
        self.assertEqual(
            self.reason(points=6), "4 to 8 points allow normal cars only."
        )


if __name__ == "__main__":
    unittest.main()
