# VF6 Update vehicle mileage - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.update_mileage import update_mileage


def update(current=1000, new=1100, last=0, vehicle="car", fuel="petrol", status="available"):
    return update_mileage(vehicle, fuel, status, current, new, last)


class updateMileageBranchTests(unittest.TestCase):

    # Branch 1 true: vehicle type is not car, van or minibus
    def testBadVehicle(self):
        self.assertEqual(update(vehicle="bike")["reason"], "Vehicle type must be car, van or minibus.")

    # Branch 2 true via the first operand: current reading is bad
    def testBadCurrent(self):
        self.assertEqual(update(current=-1)["reason"], "Readings must be numbers that are not negative.")

    # Branch 2 true via the second operand: new reading is bad
    def testBadNew(self):
        self.assertEqual(update(new="1100")["result"], "invalid")

    # Branch 2 true via the third operand: last service reading is bad
    def testBadLast(self):
        self.assertEqual(update(last=None)["result"], "invalid")

    # Branch 3 true: last service reading above the current reading
    def testLastAboveCurrent(self):
        self.assertEqual(update(last=2000)["reason"],
                         "Last service reading cannot be above the current reading.")

    # Branch 4 true: retired
    def testRetired(self):
        self.assertEqual(update(status="retired")["reason"], "A retired vehicle cannot be updated.")

    # Branch 5 true: new reading lower than current
    def testLower(self):
        self.assertEqual(update(new=900)["reason"], "New reading cannot be lower than the current one.")

    # A minibus is accepted and uses the van limit
    def testMinibus(self):
        self.assertEqual(update(current=7600, new=7700, vehicle="minibus")["service_flag"], "service needed")

    # Branch 6 true and false: electric or not
    def testElectric(self):
        self.assertEqual(update(current=11990, new=12000, fuel="electric")["service_flag"], "none")
        self.assertEqual(update(current=11990, new=12000, fuel="petrol")["service_flag"], "service needed")

    # Flag branch 1: service needed
    def testServiceNeeded(self):
        self.assertEqual(update(current=10500, new=10600)["service_flag"], "service needed")

    # Flag branch 2: service soon
    def testServiceSoon(self):
        self.assertEqual(update(current=9700, new=9800)["service_flag"], "service soon")

    # Flag branch 3: none
    def testNoFlag(self):
        self.assertEqual(update()["service_flag"], "none")

    # Suspicious jump true and false (no branch, but checked here too)
    def testSuspicious(self):
        self.assertEqual(update(new=2500)["suspicious"], True)
        self.assertEqual(update(new=1100)["suspicious"], False)


if __name__ == "__main__":
    unittest.main()
