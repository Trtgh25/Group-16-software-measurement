# VF1 Register a vehicle - symbolic execution testing
# Symbolic inputs: P plate, V vin, E existing plates, C current year, Y year, S seats,
# T vehicle type, F fuel. compact(x) means the plate with spaces removed and in capitals.
# Each test covers one feasible path through the symbolic execution tree, with its path
# condition above it.

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


class registerVehicleSymbolicTests(unittest.TestCase):

    def result(self, plate="AB12 CDE", vin=VIN, year=2020, seats=5,
               vehicle_type="car", fuel="petrol", existing=None, currentYear=CURRENT_YEAR):
        if existing is None:
            existing = []
        return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                                existing, currentYear)

    # Path 1: P is not text OR P is blank
    def testP1BadPlate(self):
        self.assertEqual(self.result(plate=None)["result"], "invalid")
        self.assertEqual(self.result(plate="  ")["result"], "invalid")

    # Path 2: P is non-blank text AND (V is not text OR V is blank)
    def testP2BadVin(self):
        self.assertEqual(self.result(vin=None)["result"], "invalid")
        self.assertEqual(self.result(vin="  ")["result"], "invalid")

    # Path 3: V is non-blank text AND (E is not a list, tuple or set OR an item of E is not text)
    def testP3BadExistingPlates(self):
        result = register_vehicle("AB12 CDE", VIN, 2020, 5, "car", "petrol", None, CURRENT_YEAR)
        self.assertEqual(result["result"], "invalid")
        self.assertEqual(self.result(existing=["AB12 XYZ", 7])["result"], "invalid")

    # Path 4: E is fine AND (C is a bool OR C is not an int)
    def testP4BadCurrentYear(self):
        self.assertEqual(self.result(currentYear=True)["result"], "invalid")
        self.assertEqual(self.result(currentYear="2026")["result"], "invalid")

    # Path 5: C is an int AND compact(P) is in compact(E)
    def testP5DuplicatePlate(self):
        self.assertIn("already exists",
                      self.result(plate="ab12cde", existing=["AB12 CDE"])["reason"])

    # Path 6: compact(P) not in compact(E) AND len(V) != 17
    def testP6VinWrongLength(self):
        self.assertEqual(self.result(vin="ABC")["result"], "rejected")

    # Path 7: V has 17 characters AND (Y is a bool OR Y is not an int)
    def testP7YearWrongType(self):
        self.assertEqual(self.result(year=False)["result"], "invalid")
        self.assertEqual(self.result(year=1999.5)["result"], "invalid")

    # Path 8: Y is an int AND (Y < 1990 OR Y > C)
    def testP8YearOutOfRange(self):
        self.assertEqual(self.result(year=1980)["result"], "rejected")
        self.assertEqual(self.result(year=CURRENT_YEAR + 1)["result"], "rejected")

    # Path 9: 1990 <= Y <= C AND (S is a bool OR S is not an int)
    def testP9SeatsWrongType(self):
        self.assertEqual(self.result(seats=True)["result"], "invalid")
        self.assertEqual(self.result(seats="four")["result"], "invalid")

    # Path 10: S is an int AND (S < 1 OR S > 9)
    def testP10SeatsOutOfRange(self):
        self.assertEqual(self.result(seats=-3)["result"], "rejected")
        self.assertEqual(self.result(seats=12)["result"], "rejected")

    # Path 11: 1 <= S <= 9 AND tidy(T) not in {car, van, minibus}
    def testP11BadType(self):
        self.assertIn("Type", self.result(vehicle_type="tractor")["reason"])

    # Path 12: tidy(T) valid AND tidy(F) not in {petrol, diesel, electric, hybrid}
    def testP12BadFuel(self):
        self.assertIn("Fuel", self.result(fuel="coal")["reason"])

    # Path 13: every condition above is false
    def testP13Registered(self):
        self.assertEqual(self.result()["result"], "registered")
        self.assertEqual(self.result(existing=["ZZ99 ZZZ"])["result"], "registered")


if __name__ == "__main__":
    unittest.main()
