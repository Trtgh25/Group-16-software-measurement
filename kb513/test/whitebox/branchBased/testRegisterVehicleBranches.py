# VF1 Register a vehicle - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


class registerVehicleBranchTests(unittest.TestCase):

    def result(self, plate="AB12 CDE", vin=VIN, year=2020, seats=5,
               vehicle_type="car", fuel="petrol", existing=None, currentYear=CURRENT_YEAR):
        if existing is None:
            existing = []
        return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                                existing, currentYear)

    # Branch 1 true via the isinstance operand: plate is not text
    def testPlateNotText(self):
        self.assertEqual(self.result(plate=None)["reason"], "Plate number is required.")

    # Branch 1 true via the blank operand: plate is only spaces
    def testPlateBlank(self):
        self.assertEqual(self.result(plate="   ")["reason"], "Plate number is required.")

    # Branch 2 true via the isinstance operand: VIN is not text
    def testVinNotText(self):
        self.assertEqual(self.result(vin=None)["reason"], "VIN is required.")

    # Branch 2 true via the blank operand: VIN is only spaces
    def testVinBlank(self):
        self.assertEqual(self.result(vin="   ")["reason"], "VIN is required.")

    # Branch 3 true via the isinstance operand: existing plates is not a list, tuple or set
    def testExistingNotCollection(self):
        result = register_vehicle("AB12 CDE", VIN, 2020, 5, "car", "petrol", None, CURRENT_YEAR)
        self.assertEqual(result["reason"], "Existing plates must be a list of text.")

    # Branch 3 true via the any operand: an existing plate is not text
    def testExistingNotText(self):
        self.assertEqual(self.result(existing=["AB12 XYZ", 99])["reason"],
                         "Existing plates must be a list of text.")

    # Branch 3 false with each kind of collection
    def testExistingKinds(self):
        for existing in [[], ("ZZ99 ZZZ",), {"ZZ99 ZZZ"}]:
            with self.subTest(existing=existing):
                self.assertEqual(self.result(existing=existing)["result"], "registered")

    # Branch 4 true via the bool operand: current year is a bool
    def testCurrentYearIsBool(self):
        self.assertEqual(self.result(currentYear=True)["reason"],
                         "Current year must be a whole number.")

    # Branch 4 true via the int operand: current year is text
    def testCurrentYearIsText(self):
        self.assertEqual(self.result(currentYear="2026")["result"], "invalid")

    # Branch 5 true: plate already in the fleet
    def testPlateDuplicate(self):
        self.assertEqual(self.result(existing=["AB12 CDE"])["reason"],
                         "Plate number already exists.")

    # Branch 5 true when only the capitals and spacing are different
    def testPlateDuplicateSpacing(self):
        self.assertEqual(self.result(plate="AB12CDE", existing=["ab12 cde"])["reason"],
                         "Plate number already exists.")

    # Branch 6 true: VIN has the wrong length
    def testVinWrongLength(self):
        self.assertEqual(self.result(vin="SHORT")["reason"], "VIN must be exactly 17 characters.")

    # Branch 7 true via the bool operand
    def testYearIsBool(self):
        self.assertEqual(self.result(year=True)["reason"], "Year must be a whole number.")

    # Branch 7 true via the int operand
    def testYearIsText(self):
        self.assertEqual(self.result(year="2020")["reason"], "Year must be a whole number.")

    # Branch 8 true via the old year operand
    def testYearTooOld(self):
        self.assertEqual(self.result(year=1989)["reason"],
                         "Year must be between 1990 and this year.")

    # Branch 8 true via the future year operand
    def testYearInFuture(self):
        self.assertEqual(self.result(year=2027)["reason"],
                         "Year must be between 1990 and this year.")

    # Branch 9 true via the bool operand
    def testSeatsIsBool(self):
        self.assertEqual(self.result(seats=True)["reason"], "Seats must be a whole number.")

    # Branch 9 true via the int operand
    def testSeatsIsText(self):
        self.assertEqual(self.result(seats="5")["reason"], "Seats must be a whole number.")

    # Branch 10 true via the too few seats operand
    def testSeatsTooFew(self):
        self.assertEqual(self.result(seats=0)["reason"], "Seats must be between 1 and 9.")

    # Branch 10 true via the too many seats operand
    def testSeatsTooMany(self):
        self.assertEqual(self.result(seats=10)["reason"], "Seats must be between 1 and 9.")

    # Branch 11 true: unknown vehicle type
    def testUnknownType(self):
        self.assertEqual(self.result(vehicle_type="bus")["reason"],
                         "Type must be car, van or minibus.")

    # Branch 12 true: unknown fuel
    def testUnknownFuel(self):
        self.assertEqual(self.result(fuel="steam")["reason"],
                         "Fuel must be petrol, diesel, electric or hybrid.")

    # All branches false: the vehicle is registered
    def testRegistered(self):
        self.assertEqual(self.result()["result"], "registered")


if __name__ == "__main__":
    unittest.main()
