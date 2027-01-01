# VF7 Search and filter the fleet - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.search_fleet import search_fleet

CAR = {"plate": "C1", "type": "car", "seats": 5, "fuel": "petrol",
       "status": "available", "price": 30, "mileage": 1000}


def with_changes(**changes):
    item = dict(CAR)
    item.update(changes)
    return item


def run(fleet=None, kind="car", seats=4, fuel="petrol", only=True, sort="seats"):
    if fleet is None:
        fleet = [CAR]
    return search_fleet(fleet, kind, seats, fuel, only, sort)["result"]


class searchFleetConcolicTests(unittest.TestCase):

    # C01 seed: one car (5 seats, petrol, available) with every filter and a sort given
    # Path: fleet is a list, S is an int >= 1, O in SORTS, type same, seats enough,
    # fuel same, available, then sorted
    def testC01Seed(self):
        self.assertEqual(run(), "found")

    # C02 flip "status is available" -> booked
    def testC02FlipStatus(self):
        self.assertEqual(run([with_changes(status="booked")]), "none")

    # C03 flip "fuel is the same" -> diesel car
    def testC03FlipFuel(self):
        self.assertEqual(run([with_changes(fuel="diesel")]), "none")

    # C04 flip "seats enough" -> only 3 seats
    def testC04FlipSeats(self):
        self.assertEqual(run([with_changes(seats=3)]), "none")

    # C05 flip "type is the same" -> a van
    def testC05FlipType(self):
        self.assertEqual(run([with_changes(type="van")]), "none")

    # C06 flip "sort is given" -> no sort
    def testC06FlipSortGiven(self):
        self.assertEqual(run(sort=None), "found")

    # C07 flip "sort is valid" -> bad sort
    def testC07FlipSortValid(self):
        self.assertEqual(run(sort="colour"), "invalid")

    # C08 flip "S >= 1" -> S = 0
    def testC08FlipSeatsLow(self):
        self.assertEqual(run(seats=0), "invalid")

    # C09 flip "S is an int" -> text
    def testC09FlipSeatsType(self):
        self.assertEqual(run(seats="4"), "invalid")

    # C10 flip "S is given" -> no minimum
    def testC10FlipSeatsGiven(self):
        self.assertEqual(run(seats=None), "found")

    # C11 flip "fleet is a list" -> text
    def testC11FlipFleetType(self):
        self.assertEqual(run("fleet"), "invalid")

    # C12 flip "type filter given" -> no filters at all (type, fuel and available all off)
    def testC12FlipFiltersGiven(self):
        self.assertEqual(run([with_changes(type="van", fuel="diesel", status="booked")],
                             kind=None, seats=None, fuel=None, only=False, sort=None), "found")

    # C13 flip "A is true" -> only available is off, so a booked car is kept
    def testC13FlipOnlyAvailable(self):
        self.assertEqual(run([with_changes(status="booked")], only=False), "found")

    # C15 flip "the filters are passed in" -> the filters are left out so the defaults are used
    def testC15FlipDefaults(self):
        self.assertEqual(search_fleet([with_changes(type="van", status="booked")])["result"], "found")

    # C14 flip "the fleet has a vehicle" -> empty fleet
    def testC14FlipFleetNotEmpty(self):
        self.assertEqual(run([]), "none")


if __name__ == "__main__":
    unittest.main()
