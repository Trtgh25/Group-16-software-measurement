# MD8 Account status - random-based testing
# Random account histories with a fixed seed so runs repeat

import random
import unittest

from drivers.accountStatus import getAccountStatus


class accountStatusRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, late, damage, abusive, owes):
        if abusive:
            return "banned"
        if owes or late >= 3 or damage >= 3 or (late == 2 and damage == 2):
            return "suspended"
        if late == 2 or damage == 2:
            return "warning"
        return "active"

    def testRandomHistories(self):
        for sample in range(200):
            late = self.rng.randint(0, 5)
            damage = self.rng.randint(0, 5)
            abusive = self.rng.random() < 0.1
            owes = self.rng.random() < 0.2

            with self.subTest(late=late, damage=damage, abusive=abusive, owes=owes):
                self.assertEqual(
                    getAccountStatus(late, damage, abusive, owes)["status"],
                    self.expected(late, damage, abusive, owes),
                )

    def testRandomNegativeCounts(self):
        for sample in range(30):
            late, damage = self.rng.randint(0, 5), self.rng.randint(0, 5)
            if self.rng.random() < 0.5:
                late = -self.rng.randint(1, 10)
            else:
                damage = -self.rng.randint(1, 10)

            with self.subTest(late=late, damage=damage):
                self.assertEqual(
                    getAccountStatus(late, damage, False, False)["status"], "invalid"
                )

    def testRandomBadTypes(self):
        for sample in range(40):
            values = [0, 0, False, False]
            position = self.rng.randint(0, 3)
            if position < 2:
                values[position] = self.rng.choice(["1", 2.5, None, True])
            else:
                values[position] = self.rng.choice(["yes", 1, None])

            with self.subTest(values=values):
                self.assertEqual(getAccountStatus(*values)["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
