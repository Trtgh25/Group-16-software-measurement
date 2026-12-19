# VF1 Register a vehicle - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


class registerVehicleBranchTests(unittest.TestCase):

    def result(self, plate="AB12 CDE", vin=VIN, year=2020, seats=5,
               vehicle_type="car", fuel="petrol", existing=None):
        return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                                existing or [], CURRENT_YEAR)

    # Branch 1 true via the isinstance operand: plate is not text
    def testPlateNotText(self):
        self.assertEqual(self.result(plate=None)["reason"], "Plate number is required.")

    # Branch 1 true via the blank operand: plate is only spaces
    def testPlateBlank(self):
        self.assertEqual(self.result(plate="   ")["reason"], "Plate number is required.")

    # Branch 2 true: plate already in the fleet
    def testPlateDuplicate(self):
        self.assertEqual(self.result(existing=["AB12 CDE"])["reason"],
                         "Plate number already exists.")

    # Branch 3 true via the isinstance operand: VIN is not text
    def testVinNotText(self):
        self.assertEqual(self.result(vin=None)["reason"], "VIN must be exactly 17 characters.")

    # Branch 3 true via the length operand: VIN is too short
    def testVinWrongLength(self):
        self.assertEqual(self.result(vin="SHORT")["reason"], "VIN must be exactly 17 characters.")

    # Branch 4 true via the bool operand
    def testYearIsBool(self):
        self.assertEqual(self.result(year=True)["reason"], "Year must be a whole number.")

    # Branch 4 true via the int operand
    def testYearIsText(self):
        self.assertEqual(self.result(year="2020")["reason"], "Year must be a whole number.")

    # Branch 5 true via the old year operand
    def testYearTooOld(self):
        self.assertEqual(self.result(year=1989)["reason"],
                         "Year must be between 1990 and this year.")

    # Branch 5 true via the future year operand
    def testYearInFuture(self):
        self.assertEqual(self.result(year=2027)["reason"],
                         "Year must be between 1990 and this year.")

    # Branch 6 true via the bool operand
    def testSeatsIsBool(self):
        self.assertEqual(self.result(seats=True)["reason"], "Seats must be a whole number.")

    # Branch 6 true via the int operand
    def testSeatsIsText(self):
        self.assertEqual(self.result(seats="5")["reason"], "Seats must be a whole number.")

    # Branch 7 true via the too few seats operand
    def testSeatsTooFew(self):
        self.assertEqual(self.result(seats=0)["reason"], "Seats must be between 1 and 9.")

    # Branch 7 true via the too many seats operand
    def testSeatsTooMany(self):
        self.assertEqual(self.result(seats=10)["reason"], "Seats must be between 1 and 9.")

    # Branch 8 true: unknown vehicle type
    def testUnknownType(self):
        self.assertEqual(self.result(vehicle_type="bus")["reason"],
                         "Type must be car, van or minibus.")

    # Branch 9 true: unknown fuel
    def testUnknownFuel(self):
        self.assertEqual(self.result(fuel="steam")["reason"],
                         "Fuel must be petrol, diesel, electric or hybrid.")

    # All branches false: the vehicle is registered
    def testRegistered(self):
        self.assertEqual(self.result()["result"], "registered")


if __name__ == "__main__":
    unittest.main()
