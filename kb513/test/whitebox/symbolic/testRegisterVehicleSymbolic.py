# VF1 Register a vehicle - symbolic execution testing
# Symbolic inputs: P plate, E existing plates, V vin, Y year, S seats,
# T vehicle type, F fuel, C current year. Each test covers one feasible path
# through the symbolic execution tree, with its path condition above it.

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


class registerVehicleSymbolicTests(unittest.TestCase):

    def result(self, plate="AB12 CDE", vin=VIN, year=2020, seats=5,
               vehicle_type="car", fuel="petrol", existing=None):
        return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                                existing or [], CURRENT_YEAR)

    # Path 1: P is not text OR P is blank
    def testP1BadPlate(self):
        self.assertEqual(self.result(plate=None)["result"], "rejected")
        self.assertEqual(self.result(plate="  ")["result"], "rejected")

    # Path 2: P is non-blank text AND tidy(P) is in E
    def testP2DuplicatePlate(self):
        self.assertIn("already exists",
                      self.result(plate="ab12 cde", existing=["AB12 CDE"])["reason"])

    # Path 3: tidy(P) not in E AND (V is not text OR len(V) != 17)
    def testP3BadVin(self):
        self.assertEqual(self.result(vin=None)["result"], "rejected")
        self.assertEqual(self.result(vin="ABC")["result"], "rejected")

    # Path 4: V has 17 characters AND (Y is a bool OR Y is not an int)
    def testP4YearWrongType(self):
        self.assertEqual(self.result(year=False)["result"], "invalid")
        self.assertEqual(self.result(year=1999.5)["result"], "invalid")

    # Path 5: Y is an int AND (Y < 1990 OR Y > C)
    def testP5YearOutOfRange(self):
        self.assertEqual(self.result(year=1980)["result"], "rejected")
        self.assertEqual(self.result(year=CURRENT_YEAR + 1)["result"], "rejected")

    # Path 6: 1990 <= Y <= C AND (S is a bool OR S is not an int)
    def testP6SeatsWrongType(self):
        self.assertEqual(self.result(seats=True)["result"], "invalid")
        self.assertEqual(self.result(seats="four")["result"], "invalid")

    # Path 7: S is an int AND (S < 1 OR S > 9)
    def testP7SeatsOutOfRange(self):
        self.assertEqual(self.result(seats=-3)["result"], "rejected")
        self.assertEqual(self.result(seats=12)["result"], "rejected")

    # Path 8: 1 <= S <= 9 AND tidy(T) not in {car, van, minibus}
    def testP8BadType(self):
        self.assertIn("Type", self.result(vehicle_type="tractor")["reason"])

    # Path 9: tidy(T) valid AND tidy(F) not in {petrol, diesel, electric, hybrid}
    def testP9BadFuel(self):
        self.assertIn("Fuel", self.result(fuel="coal")["reason"])

    # Path 10: every condition above is false
    def testP10Registered(self):
        self.assertEqual(self.result()["result"], "registered")


if __name__ == "__main__":
    unittest.main()
