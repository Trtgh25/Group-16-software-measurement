# VF9 Retire a vehicle - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.can_retire import can_retire


def retire(age=5, mileage=50000, fuel="petrol", repair=1000, value=10000,
           status="available", bookings=False):
    return can_retire(age, mileage, fuel, repair, value, status, bookings)["result"]


class canRetireConcolicTests(unittest.TestCase):

    # C01 seed: 5 year old petrol car, 50,000 miles, 1,000 repair on a 10,000 value
    # Path: numbers ok, V > 0, B is a bool, not retired, no bookings, not electric,
    # A <= 12, M <= 150000, R * 10 <= V * 6
    def testC01Seed(self):
        self.assertEqual(retire(), "keep")

    # C02 flip "R * 10 <= V * 6" -> R = 7,000
    def testC02FlipRepair(self):
        self.assertEqual(retire(repair=7000), "retire")

    # C14 from C02 solve "R * 10 > V * 6" again at its edge with pennies: V = 10000.15 gives
    # V * 6 = 60000.90, so R = 6000.09 keeps and R = 6000.10 retires
    def testC14RepairEdgePennies(self):
        self.assertEqual(retire(repair=6000.09, value=10000.15), "keep")
        self.assertEqual(retire(repair=6000.10, value=10000.15), "retire")

    # C03 flip "M <= 150000" -> M = 160,000
    def testC03FlipMileage(self):
        self.assertEqual(retire(mileage=160000), "retire")

    # C04 from C03 flip "F is not electric" -> electric, so the limit is 200,000
    def testC04FlipElectric(self):
        self.assertEqual(retire(mileage=160000, fuel="electric"), "keep")

    # C05 flip "A <= 12" -> A = 13
    def testC05FlipAge(self):
        self.assertEqual(retire(age=13), "retire")

    # C06 flip "no bookings" -> B = True
    def testC06FlipBookings(self):
        self.assertEqual(retire(bookings=True), "rejected")

    # C07 flip "not retired" -> S = retired
    def testC07FlipRetired(self):
        self.assertEqual(retire(status="retired"), "rejected")

    # C08 flip "B is a bool" -> B = None
    def testC08FlipFlagType(self):
        self.assertEqual(retire(bookings=None), "invalid")

    # C09 flip "V > 0" -> V = 0
    def testC09FlipValue(self):
        self.assertEqual(retire(value=0), "invalid")

    # C10 flip "V is a number" -> text
    def testC10FlipValueType(self):
        self.assertEqual(retire(value="10000"), "invalid")

    # C11 flip "R is a good number" -> R = -1
    def testC11FlipRepairNumber(self):
        self.assertEqual(retire(repair=-1), "invalid")

    # C12 flip "M is a good number" -> M = text
    def testC12FlipMileageNumber(self):
        self.assertEqual(retire(mileage="lots"), "invalid")

    # C13 flip "A is a good number" -> A = None
    def testC13FlipAgeNumber(self):
        self.assertEqual(retire(age=None), "invalid")


if __name__ == "__main__":
    unittest.main()
