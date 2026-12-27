# VF6 Update vehicle mileage - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.update_mileage import update_mileage


def update(current=5000, new=5100, last=0, vehicle="car", fuel="petrol", status="available"):
    return update_mileage(vehicle, fuel, status, current, new, last)


class updateMileageConcolicTests(unittest.TestCase):

    # C01 seed: petrol car, 5,000 to 5,100 miles, last service at 0
    # Path: V is car, readings ok, L <= C, not retired, N >= C, not electric, R > 500
    def testC01Seed(self):
        result = update()
        self.assertEqual(result["result"], "updated")
        self.assertEqual(result["service_flag"], "none")

    # C02 flip "R > 500" -> R = 300
    def testC02FlipServiceSoon(self):
        self.assertEqual(update(current=9600, new=9700)["service_flag"], "service soon")

    # C03 from C02 flip "R >= 0" -> R = -100
    def testC03FlipServiceNeeded(self):
        self.assertEqual(update(current=10000, new=10100)["service_flag"], "service needed")

    # C04 from the seed flip "F is not electric" -> electric (R is now much bigger)
    def testC04FlipElectric(self):
        self.assertEqual(update(current=10000, new=10100, fuel="electric")["service_flag"], "none")

    # C05 flip "N >= C" -> N below C
    def testC05FlipLower(self):
        self.assertEqual(update(new=4900)["result"], "rejected")

    # C06 flip "S is not retired" -> retired
    def testC06FlipRetired(self):
        self.assertEqual(update(status="retired")["result"], "rejected")

    # C07 flip "L <= C" -> L above C
    def testC07FlipLast(self):
        self.assertEqual(update(last=6000)["result"], "invalid")

    # C08 flip "L is a good number" -> L = None
    def testC08FlipLastType(self):
        self.assertEqual(update(last=None)["result"], "invalid")

    # C09 flip "N is a good number" -> N = negative
    def testC09FlipNewNegative(self):
        self.assertEqual(update(new=-5)["result"], "invalid")

    # C10 flip "C is a good number" -> C = text
    def testC10FlipCurrentType(self):
        self.assertEqual(update(current="5000")["result"], "invalid")

    # C11 flip "V is car, van or minibus" -> V = bike
    def testC11FlipVehicle(self):
        self.assertEqual(update(vehicle="bike")["result"], "invalid")

    # C13 the seed with the third vehicle value (minibus)
    def testC13Minibus(self):
        self.assertEqual(update(vehicle="minibus", current=7600, new=7700)["service_flag"], "service needed")

    # C12 the seed with the other vehicle value (van) and a big jump
    def testC12VanBigJump(self):
        result = update(vehicle="van", new=7000)
        self.assertEqual(result["suspicious"], True)
        self.assertEqual(result["service_flag"], "service soon")


if __name__ == "__main__":
    unittest.main()
