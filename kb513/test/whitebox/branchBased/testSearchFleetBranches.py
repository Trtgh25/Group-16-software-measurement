# VF7 Search and filter the fleet - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.search_fleet import search_fleet

CAR = {"plate": "C1", "type": "car", "seats": 5, "fuel": "petrol",
       "status": "available", "price": 30, "mileage": 1000}
VAN = {"plate": "V1", "type": "van", "seats": 3, "fuel": "diesel",
       "status": "booked", "price": 45, "mileage": 9000}


def find(fleet, kind=None, seats=None, fuel=None, only=False, sort=None):
    return search_fleet(fleet, kind, seats, fuel, only, sort)


class searchFleetBranchTests(unittest.TestCase):

    # Branch 1 true: fleet is not a list
    def testFleetNotList(self):
        self.assertEqual(find("cars")["reason"], "Fleet must be a list of vehicles.")

    # Branch 2 true via the second operand: not a whole number
    def testSeatsNotInt(self):
        self.assertEqual(find([CAR], seats="2")["reason"], "Minimum seats must be at least 1.")

    # Branch 2 true via the third operand: below 1
    def testSeatsBelowOne(self):
        self.assertEqual(find([CAR], seats=0)["result"], "invalid")

    # Branch 2 false because min seats is not given (first operand false)
    def testSeatsNotGiven(self):
        self.assertEqual(find([CAR], seats=None)["result"], "found")

    # Branch 3 true: sort is not one of the three
    def testBadSort(self):
        self.assertEqual(find([CAR], sort="colour")["reason"], "Sort must be seats, price or mileage.")

    # Loop is skipped when the fleet is empty
    # Filters left out: only the fleet is given (the default values are used)
    def testDefaultFilters(self):
        fleet = [{"plate": "C1", "type": "car", "seats": 5, "fuel": "petrol",
                  "status": "booked", "price": 30, "mileage": 1000}]
        self.assertEqual(search_fleet(fleet)["result"], "found")

    def testEmptyFleet(self):
        self.assertEqual(find([])["result"], "none")

    # Type filter: given and different (skipped), given and same (kept), not given
    def testTypeFilter(self):
        self.assertEqual(find([CAR, VAN], kind="van")["vehicles"], [VAN])
        self.assertEqual(find([CAR, VAN], kind="car")["vehicles"], [CAR])
        self.assertEqual(find([CAR, VAN])["vehicles"], [CAR, VAN])

    # Seats filter: given and too few (skipped), given and enough (kept)
    def testSeatsFilter(self):
        self.assertEqual(find([CAR, VAN], seats=4)["vehicles"], [CAR])
        self.assertEqual(find([CAR, VAN], seats=3)["vehicles"], [CAR, VAN])

    # Fuel filter: given and different (skipped), given and same (kept)
    def testFuelFilter(self):
        self.assertEqual(find([CAR, VAN], fuel="diesel")["vehicles"], [VAN])
        self.assertEqual(find([CAR, VAN], fuel="petrol")["vehicles"], [CAR])

    # Only available: true and not available (skipped), true and available (kept), false
    def testOnlyAvailable(self):
        self.assertEqual(find([CAR, VAN], only=True)["vehicles"], [CAR])
        self.assertEqual(find([CAR, VAN], only=False)["vehicles"], [CAR, VAN])

    # Sort branch true and false
    def testSortBranch(self):
        self.assertEqual(find([VAN, CAR], sort="price")["vehicles"], [CAR, VAN])
        self.assertEqual(find([VAN, CAR])["vehicles"], [VAN, CAR])

    # Nothing matches
    def testNoMatches(self):
        self.assertEqual(find([CAR], kind="van")["reason"], "No vehicles found.")

    # Something matches
    def testMatches(self):
        self.assertEqual(find([CAR, VAN])["reason"], "2 vehicle(s) found.")


if __name__ == "__main__":
    unittest.main()
