# MD8 Account status - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from drivers.accountStatus import getAccountStatus


class accountStatusBranchTests(unittest.TestCase):

    def reason(self, late=0, damage=0, abusive=False, owes=False):
        return getAccountStatus(late, damage, abusive, owes)["reason"]

    # Branch 1 true: a count is not a whole number
    def testCountNotWhole(self):
        self.assertEqual(
            self.reason(damage="1"),
            "Late returns and damage incidents must be whole numbers.",
        )

    # Branch 2 true: a count is negative
    def testNegative(self):
        self.assertEqual(self.reason(late=-3), "Counts cannot be negative.")

    # Branch 3 true: a yes/no answer is not True or False
    def testAnswerNotBoolean(self):
        self.assertEqual(
            self.reason(abusive="false"),
            "Abusive and owes money answers must be yes or no.",
        )

    # Branch 4 true: abusive behaviour reported
    def testBanned(self):
        self.assertEqual(
            self.reason(abusive=True),
            "Abusive behaviour was reported. Contact customer services.",
        )

    # Branch 5 true: money owed
    def testOwes(self):
        self.assertEqual(
            self.reason(owes=True), "Money is owed. Suspended until it is paid."
        )

    # Branch 6 true: 3 or more of either
    def testThreeOrMore(self):
        self.assertEqual(
            self.reason(damage=4),
            "3 or more late returns or damage incidents in 12 months.",
        )

    # Branch 7 true: 2 of both
    def testTwoAndTwo(self):
        self.assertEqual(
            self.reason(late=2, damage=2),
            "2 late returns and 2 damage incidents in 12 months.",
        )

    # Branch 8 true: exactly 2 of one
    def testWarning(self):
        self.assertEqual(
            self.reason(late=2), "2 late returns or damage incidents in 12 months."
        )

    # Branch 8 false: active
    def testActive(self):
        self.assertEqual(self.reason(late=1, damage=1), "Account in good standing.")


if __name__ == "__main__":
    unittest.main()
