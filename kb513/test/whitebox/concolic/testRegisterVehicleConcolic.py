# VF1 Register a vehicle - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


class registerVehicleConcolicTests(unittest.TestCase):

    def result(self, plate="AB12 CDE", vin=VIN, year=2020, seats=5,
               vehicle_type="car", fuel="petrol", existing=None, currentYear=CURRENT_YEAR):
        if existing is None:
            existing = []
        return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                                existing, currentYear)

    # C01 seed: plate AB12 CDE, 17 character VIN, year 2020, 5 seats, car, petrol
    # Path: plate and VIN are non-blank text, existing plates is a list of text, current year
    # is an int, the plate is not a duplicate, VIN has length 17, year is an int in range,
    # seats is an int in range, type valid, fuel valid
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "registered")

    # C02 flip "fuel is valid" -> fuel = steam
    def testC02FlipFuel(self):
        self.assertEqual(self.result(fuel="steam")["result"], "rejected")

    # C03 flip "type is valid" -> type = bus
    def testC03FlipType(self):
        self.assertEqual(self.result(vehicle_type="bus")["result"], "rejected")

    # C04 flip "seats <= 9" -> seats = 10
    def testC04FlipSeatsUpper(self):
        self.assertEqual(self.result(seats=10)["result"], "rejected")

    # C05 flip "seats >= 1" -> seats = 0
    def testC05FlipSeatsLower(self):
        self.assertEqual(self.result(seats=0)["result"], "rejected")

    # C06 flip "seats is an int" -> seats = 5.5
    def testC06FlipSeatsType(self):
        self.assertEqual(self.result(seats=5.5)["result"], "invalid")

    # C07 flip "year <= current year" -> year = 2027
    def testC07FlipYearUpper(self):
        self.assertEqual(self.result(year=2027)["result"], "rejected")

    # C08 flip "year >= 1990" -> year = 1989
    def testC08FlipYearLower(self):
        self.assertEqual(self.result(year=1989)["result"], "rejected")

    # C09 flip "year is an int" -> year = 2020 as text
    def testC09FlipYearType(self):
        self.assertEqual(self.result(year="2020")["result"], "invalid")

    # C10 flip "VIN has 17 characters" -> 16 characters
    def testC10FlipVinLength(self):
        self.assertEqual(self.result(vin=VIN[:16])["result"], "rejected")

    # C11 flip "VIN is text" -> VIN = None
    def testC11FlipVinType(self):
        self.assertEqual(self.result(vin=None)["result"], "invalid")

    # C12 flip "plate not in existing plates" -> plate already in the fleet
    def testC12FlipDuplicate(self):
        self.assertEqual(self.result(existing=["AB12 CDE"])["result"], "rejected")

    # C13 flip "plate is non-blank" -> plate is spaces
    def testC13FlipBlankPlate(self):
        self.assertEqual(self.result(plate="   ")["result"], "invalid")

    # C14 flip "plate is text" -> plate is a number
    def testC14FlipPlateType(self):
        self.assertEqual(self.result(plate=1234)["result"], "invalid")

    # C15 flip "plate is not a duplicate" when only the spacing is different
    def testC15FlipDuplicateSpacing(self):
        self.assertEqual(self.result(plate="AB12CDE", existing=["ab12 cde"])["result"], "rejected")

    # C16 flip "VIN is non-blank" -> VIN is spaces
    def testC16FlipBlankVin(self):
        self.assertEqual(self.result(vin="   ")["result"], "invalid")

    # C17 flip "existing plates is a list, tuple or set" -> None
    def testC17FlipExistingType(self):
        result = register_vehicle("AB12 CDE", VIN, 2020, 5, "car", "petrol", None, CURRENT_YEAR)
        self.assertEqual(result["result"], "invalid")

    # C18 flip "every existing plate is text" -> one is a number
    def testC18FlipExistingItems(self):
        self.assertEqual(self.result(existing=["AB12 XYZ", 12])["result"], "invalid")

    # C19 flip "current year is an int" -> text
    def testC19FlipCurrentYear(self):
        self.assertEqual(self.result(currentYear="2026")["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
