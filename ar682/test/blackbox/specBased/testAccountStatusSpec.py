# MD8 Account status - specification-based testing
# Techniques: equivalence partitioning, boundary value analysis and
# decision table testing

import unittest

from drivers.accountStatus import getAccountStatus


def status(late=0, damage=0, abusive=False, owes=False):
    return getAccountStatus(late, damage, abusive, owes)["status"]


class accountStatusSpecTests(unittest.TestCase):

    # Boundary values for late returns on their own
    def testLateReturnBoundaries(self):
        cases = [(0, "active"), (1, "active"), (2, "warning"),
                 (3, "suspended"), (10, "suspended")]

        for late, expected in cases:
            with self.subTest(late=late):
                self.assertEqual(status(late=late), expected)

    # Boundary values for damage incidents on their own
    def testDamageBoundaries(self):
        cases = [(1, "active"), (2, "warning"), (3, "suspended")]

        for damage, expected in cases:
            with self.subTest(damage=damage):
                self.assertEqual(status(damage=damage), expected)

    # Decision table: combinations of counts
    def testCountCombinations(self):
        cases = [
            (1, 1, "active"),
            (2, 1, "warning"),
            (1, 2, "warning"),
            (2, 2, "suspended"),
            (3, 0, "suspended"),
            (0, 3, "suspended"),
        ]

        for late, damage, expected in cases:
            with self.subTest(late=late, damage=damage):
                self.assertEqual(status(late=late, damage=damage), expected)

    # Decision table: abusive beats everything, owing money beats counts
    def testPriority(self):
        cases = [
            ({"abusive": True}, "banned"),
            ({"abusive": True, "owes": True, "late": 5}, "banned"),
            ({"owes": True}, "suspended"),
            ({"owes": True, "late": 2}, "suspended"),
        ]

        for change, expected in cases:
            with self.subTest(change=change):
                self.assertEqual(status(**change), expected)

    # Invalid partitions: negative, not whole numbers, yes/no not booleans
    def testInvalidInputs(self):
        cases = [
            {"late": -1},
            {"damage": -1},
            {"late": "2"},
            {"damage": 1.5},
            {"late": None},
            {"late": True},
            {"abusive": "no"},
            {"owes": None},
            {"owes": 0},
        ]

        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(status(**change), "invalid")


if __name__ == "__main__":
    unittest.main()
