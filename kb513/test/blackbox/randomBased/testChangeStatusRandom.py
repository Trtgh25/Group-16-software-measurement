# VF3 Change vehicle status - random-based testing
# Random statuses (and some random junk) checked against an independent oracle

import random
import unittest

from fleet.change_status import change_status

STATUSES = ["available", "booked", "in_maintenance", "out_of_service", "retired"]


def expected(current, new, inspection):
    """Oracle written separately from the real code, as a list of allowed moves."""
    if current not in STATUSES or new not in STATUSES:
        return "invalid"
    moves = [("available", "booked"), ("available", "in_maintenance"),
             ("available", "out_of_service"), ("available", "retired"),
             ("booked", "available"), ("booked", "out_of_service"), ("booked", "retired"),
             ("in_maintenance", "available"), ("in_maintenance", "out_of_service"),
             ("out_of_service", "booked"), ("out_of_service", "in_maintenance"),
             ("out_of_service", "retired")]
    if (current, new) == ("out_of_service", "available"):
        return "allowed" if inspection is True else "rejected"
    return "allowed" if (current, new) in moves else "rejected"


class changeStatusRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(513)

    def testRandomValidStatuses(self):
        for sample in range(200):
            current = self.rng.choice(STATUSES)
            new = self.rng.choice(STATUSES)
            inspection = self.rng.choice([True, False, None])
            with self.subTest(current=current, new=new, inspection=inspection):
                result = change_status(current, new, inspection)
                want = expected(current, new, inspection) if current != new else "rejected"
                self.assertEqual(result["result"], want)

    def testRandomMessyText(self):
        for sample in range(100):
            current = self.rng.choice(STATUSES)
            new = self.rng.choice(STATUSES)
            messyCurrent = (" " * self.rng.randint(0, 2) + current.replace("_", self.rng.choice(["_", " "])).upper()
                            + " " * self.rng.randint(0, 2))
            messyNew = new.replace("_", self.rng.choice(["_", " "])).title()
            with self.subTest(current=messyCurrent, new=messyNew):
                result = change_status(messyCurrent, messyNew, True)
                want = expected(current, new, True) if current != new else "rejected"
                self.assertEqual(result["result"], want)

    def testRandomJunk(self):
        junk = ["", "abc", "fly", None, 42, 3.5, "AVAILABLE!", "avail able"]
        for sample in range(60):
            first = self.rng.choice(junk + STATUSES)
            second = self.rng.choice(junk)
            if self.rng.random() < 0.5:
                first, second = second, first
            with self.subTest(first=first, second=second):
                self.assertEqual(change_status(first, second, True)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
