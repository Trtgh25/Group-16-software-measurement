# MD8 Account status - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from drivers.accountStatus import getAccountStatus


class accountStatusConcolicTests(unittest.TestCase):

    def status(self, late=1, damage=0, abusive=False, owes=False):
        return getAccountStatus(late, damage, abusive, owes)["status"]

    # C01 seed: 1 late return, no damage, not abusive, owes nothing
    # Path: whole numbers, not negative, booleans, not A, not O, both < 3,
    # not 2 and 2, neither = 2
    def testC01Seed(self):
        self.assertEqual(self.status(), "active")

    # C02 flip "neither = 2" -> late = 2
    def testC02FlipWarning(self):
        self.assertEqual(self.status(late=2), "warning")

    # C03 flip "not 2 and 2" -> late = 2, damage = 2
    def testC03FlipTwoAndTwo(self):
        self.assertEqual(self.status(late=2, damage=2), "suspended")

    # C04 flip "both < 3" -> damage = 3
    def testC04FlipThree(self):
        self.assertEqual(self.status(damage=3), "suspended")

    # C05 flip "not O" -> owes money
    def testC05FlipOwes(self):
        self.assertEqual(self.status(owes=True), "suspended")

    # C06 flip "not A" -> abusive reported
    def testC06FlipAbusive(self):
        self.assertEqual(self.status(abusive=True), "banned")

    # C07 flip "booleans" -> owes given as 1
    def testC07FlipBooleans(self):
        self.assertEqual(self.status(owes=1), "invalid")

    # C08 flip "not negative" -> late = -1
    def testC08FlipNegative(self):
        self.assertEqual(self.status(late=-1), "invalid")

    # C09 flip "whole numbers" -> late as text
    def testC09FlipWhole(self):
        self.assertEqual(self.status(late="1"), "invalid")


if __name__ == "__main__":
    unittest.main()
