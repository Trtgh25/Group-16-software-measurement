# VF7 Search and filter the fleet - symbolic execution testing
# Symbolic inputs: F fleet, T type filter, S min seats, U fuel filter, A only-available flag,
# O sort. For a vehicle v the filters are: v.type != T, v.seats < S, v.fuel != U and
# (A and v.status != available). A vehicle is kept when none of them is true.
# Each test covers one feasible path of the symbolic execution tree, with its path condition above it.

import unittest

from fleet.search_fleet import search_fleet


def car(**changes):
    item = {"plate": "C1", "type": "car", "seats": 5, "fuel": "petrol",
            "status": "available", "price": 30, "mileage": 1000}
    item.update(changes)
    return item


class searchFleetSymbolicTests(unittest.TestCase):

    # P1: F is not a list
    def testP1FleetNotList(self):
        self.assertEqual(search_fleet("x", None, None, None, False, None)["result"], "invalid")

    # P2: F is a list AND S is not None AND (S is not an int OR S < 1)
    def testP2BadSeats(self):
        self.assertEqual(search_fleet([], None, 0, None, False, None)["result"], "invalid")
        self.assertEqual(search_fleet([], None, "3", None, False, None)["result"], "invalid")

    # P3: S ok AND O is not None AND O not in (seats, price, mileage)
    def testP3BadSort(self):
        self.assertEqual(search_fleet([], None, None, None, False, "colour")["result"], "invalid")

    # P4: valid input AND F is empty
    def testP4EmptyFleet(self):
        self.assertEqual(search_fleet([], None, None, None, False, None)["result"], "none")

    # P5: one vehicle AND T is not None AND v.type != T
    def testP5SkippedByType(self):
        self.assertEqual(search_fleet([car()], "van", None, None, False, None)["result"], "none")

    # P6: one vehicle AND v.type matches AND S is not None AND v.seats < S
    def testP6SkippedBySeats(self):
        self.assertEqual(search_fleet([car()], "car", 6, None, False, None)["result"], "none")

    # P7: v.type and v.seats ok AND U is not None AND v.fuel != U
    def testP7SkippedByFuel(self):
        self.assertEqual(search_fleet([car()], "car", 5, "diesel", False, None)["result"], "none")

    # P8: v.type, v.seats and v.fuel ok AND A AND v.status != available
    def testP8SkippedByStatus(self):
        self.assertEqual(search_fleet([car(status="booked")], "car", 5, "petrol", True, None)["result"], "none")

    # P9: one vehicle kept AND O is None
    def testP9KeptNoSort(self):
        self.assertEqual(search_fleet([car()], "car", 5, "petrol", True, None)["result"], "found")

    # P9 again with the filters left out, so every one takes its default value
    # (T, S, U and O are None and A is False)
    def testP9DefaultFilters(self):
        self.assertEqual(search_fleet([car(status="booked")])["result"], "found")

    # P10: one vehicle kept AND O is not None (the list is sorted)
    def testP10KeptSorted(self):
        result = search_fleet([car(plate="C2", price=50), car(plate="C1", price=30)], None, None, None, False, "price")
        self.assertEqual([v["plate"] for v in result["vehicles"]], ["C1", "C2"])

    # P11: two vehicles, the first is skipped and the second is kept (the loop runs twice)
    def testP11OneSkippedOneKept(self):
        result = search_fleet([car(plate="V1", type="van"), car(plate="C2")], "car", None, None, False, None)
        self.assertEqual([v["plate"] for v in result["vehicles"]], ["C2"])


if __name__ == "__main__":
    unittest.main()
