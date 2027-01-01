# VF7 Search and filter the fleet - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.search_fleet import search_fleet


def vehicle(plate, kind, seats, fuel, status, price, mileage):
    return {"plate": plate, "type": kind, "seats": seats, "fuel": fuel,
            "status": status, "price": price, "mileage": mileage}


FLEET = [
    vehicle("AB11 AAA", "car", 5, "petrol", "available", 30, 40000),
    vehicle("AB22 BBB", "van", 3, "diesel", "booked", 45, 90000),
    vehicle("AB33 CCC", "car", 4, "electric", "available", 40, 10000),
    vehicle("AB44 DDD", "car", 7, "diesel", "in_maintenance", 55, 120000),
    vehicle("AB55 EEE", "van", 9, "electric", "available", 60, 5000),
]


def find(kind=None, seats=None, fuel=None, only=False, sort=None, fleet=FLEET):
    result = search_fleet(fleet, kind, seats, fuel, only, sort)
    return [item["plate"][2:4] for item in result["vehicles"]]


class searchFleetSpecTests(unittest.TestCase):

    # Valid partition: no filters at all gives every vehicle
    def testNoFilters(self):
        self.assertEqual(search_fleet(FLEET, None, None, None, False, None)["result"], "found")
        self.assertEqual(find(), ["11", "22", "33", "44", "55"])

    # Every filter is optional: giving only the fleet works and returns everything
    def testFiltersAreOptional(self):
        result = search_fleet(FLEET)
        self.assertEqual(result["result"], "found")
        self.assertEqual(len(result["vehicles"]), 5)
        self.assertEqual(search_fleet(FLEET, vehicle_type="van")["result"], "found")
        self.assertEqual(search_fleet([])["result"], "none")

    # Type filter (capitals and spaces are tidied)
    def testTypeFilter(self):
        self.assertEqual(find(kind="car"), ["11", "33", "44"])
        self.assertEqual(find(kind="van"), ["22", "55"])
        self.assertEqual(find(kind=" CAR "), ["11", "33", "44"])

    # Boundary: minimum seats
    def testSeatsBoundary(self):
        cases = [(1, ["11", "22", "33", "44", "55"]), (3, ["11", "22", "33", "44", "55"]),
                 (4, ["11", "33", "44", "55"]), (5, ["11", "44", "55"]),
                 (7, ["44", "55"]), (9, ["55"]), (10, [])]
        for seats, expected in cases:
            with self.subTest(seats=seats):
                self.assertEqual(find(seats=seats), expected)

    # Invalid partitions: minimum seats below 1 or not a whole number
    def testBadMinSeats(self):
        for seats in [0, -1, 2.5, "3", True]:
            with self.subTest(seats=seats):
                self.assertEqual(search_fleet(FLEET, None, seats, None, False, None)["result"], "invalid")

    # Fuel filter
    def testFuelFilter(self):
        self.assertEqual(find(fuel="electric"), ["33", "55"])
        self.assertEqual(find(fuel="petrol"), ["11"])
        self.assertEqual(find(fuel=" Diesel "), ["22", "44"])
        self.assertEqual(find(fuel="hybrid"), [])

    # Only available vehicles
    def testOnlyAvailable(self):
        self.assertEqual(find(only=True), ["11", "33", "55"])
        self.assertEqual(find(only=False), ["11", "22", "33", "44", "55"])

    # Filters used together
    def testCombinedFilters(self):
        self.assertEqual(find(kind="car", fuel="electric"), ["33"])
        self.assertEqual(find(kind="van", only=True), ["55"])
        self.assertEqual(find(kind="car", seats=5, fuel="diesel"), ["44"])
        self.assertEqual(find(kind="car", seats=5, only=True), ["11"])

    # Sorting by seats, price or mileage (smallest first)
    def testSorting(self):
        self.assertEqual(find(sort="seats"), ["22", "33", "11", "44", "55"])
        self.assertEqual(find(sort="price"), ["11", "33", "22", "44", "55"])
        self.assertEqual(find(sort="mileage"), ["55", "33", "11", "22", "44"])
        self.assertEqual(find(sort=" Price "), ["11", "33", "22", "44", "55"])

    # Sorting happens after filtering
    def testSortAndFilter(self):
        self.assertEqual(find(kind="car", sort="mileage"), ["33", "11", "44"])

    # Any other sort gives an error
    def testBadSorts(self):
        for sort in ["colour", "", "name", 5]:
            with self.subTest(sort=sort):
                result = search_fleet(FLEET, None, None, None, False, sort)
                self.assertEqual(result["result"], "invalid")
                self.assertEqual(result["reason"], "Sort must be seats, price or mileage.")

    # A "no vehicles found" message when nothing matches
    def testNoVehiclesFound(self):
        result = search_fleet(FLEET, "van", 20, None, False, None)
        self.assertEqual(result["result"], "none")
        self.assertEqual(result["reason"], "No vehicles found.")
        self.assertEqual(result["vehicles"], [])

    # An empty fleet also finds nothing
    def testEmptyFleet(self):
        self.assertEqual(search_fleet([], None, None, None, False, None)["result"], "none")

    # Invalid partition: fleet is not a list
    def testBadFleet(self):
        for fleet in [None, "cars", {"a": 1}, (1, 2)]:
            with self.subTest(fleet=fleet):
                self.assertEqual(search_fleet(fleet, None, None, None, False, None)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
