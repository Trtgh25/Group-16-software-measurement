# MD8 Account status - symbolic execution testing
# Symbolic inputs: L late returns, D damage incidents, A abusive reported,
# O owes money. Each test covers one feasible path through the symbolic
# execution tree, with its path condition written above it.

import unittest

from drivers.accountStatus import getAccountStatus


class accountStatusSymbolicTests(unittest.TestCase):

    def status(self, late=0, damage=0, abusive=False, owes=False):
        return getAccountStatus(late, damage, abusive, owes)["status"]

    # Path 1: L or D not a whole number
    def testP1NotWhole(self):
        self.assertEqual(self.status(late=2.0), "invalid")

    # Path 2: L, D whole AND (L < 0 OR D < 0)
    def testP2Negative(self):
        self.assertEqual(self.status(damage=-1), "invalid")

    # Path 3: L, D >= 0 AND (A or O not True/False)
    def testP3NotBoolean(self):
        self.assertEqual(self.status(owes="yes"), "invalid")

    # Path 4: inputs valid AND A
    def testP4Banned(self):
        self.assertEqual(self.status(abusive=True), "banned")

    # Path 5: not A AND O
    def testP5Owes(self):
        self.assertEqual(self.status(owes=True), "suspended")

    # Path 6: not A AND not O AND (L >= 3 OR D >= 3)
    def testP6ThreeOrMore(self):
        self.assertEqual(self.status(late=3), "suspended")

    # Path 7: L < 3 AND D < 3 AND L = 2 AND D = 2
    def testP7TwoAndTwo(self):
        self.assertEqual(self.status(late=2, damage=2), "suspended")

    # Path 8: not (L = 2 AND D = 2) AND (L = 2 OR D = 2)
    def testP8Warning(self):
        self.assertEqual(self.status(damage=2), "warning")

    # Path 9: L < 2 AND D < 2
    def testP9Active(self):
        self.assertEqual(self.status(late=1), "active")


if __name__ == "__main__":
    unittest.main()
