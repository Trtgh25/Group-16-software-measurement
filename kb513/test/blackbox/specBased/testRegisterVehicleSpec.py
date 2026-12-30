# VF1 Register a vehicle - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.register_vehicle import register_vehicle

CURRENT_YEAR = 2026
VIN = "1HGBH41JXMN109186"


def register(plate="AB12 CDE", vin=VIN, year=2020, seats=5, vehicle_type="car",
             fuel="petrol", existing=(), currentYear=CURRENT_YEAR):
    return register_vehicle(plate, vin, year, seats, vehicle_type, fuel,
                            list(existing), currentYear)


class registerVehicleSpecTests(unittest.TestCase):

    # Valid partitions: every allowed vehicle type
    def testValidTypes(self):
        for vehicleType in ["car", "van", "minibus"]:
            with self.subTest(vehicleType=vehicleType):
                self.assertEqual(register(vehicle_type=vehicleType)["result"], "registered")

    # Valid partitions: every allowed fuel
    def testValidFuels(self):
        for fuel in ["petrol", "diesel", "electric", "hybrid"]:
            with self.subTest(fuel=fuel):
                self.assertEqual(register(fuel=fuel)["result"], "registered")

    # Type and fuel are trimmed and not case sensitive
    def testTypeAndFuelAreTidied(self):
        result = register(vehicle_type=" VAN ", fuel="Diesel ")
        self.assertEqual(result["result"], "registered")
        self.assertEqual(result["vehicle_type"], "van")
        self.assertEqual(result["fuel"], "diesel")

    # Invalid partitions for the plate: missing or not text
    def testMissingPlate(self):
        for plate in ["", "   ", None, 1234]:
            with self.subTest(plate=plate):
                self.assertEqual(register(plate=plate)["result"], "invalid")

    # Duplicate plate, including different case and extra spaces
    def testDuplicatePlate(self):
        for plate in ["AB12 CDE", "ab12 cde", "  AB12 CDE "]:
            with self.subTest(plate=plate):
                result = register(plate=plate, existing=["AB12 CDE"])
                self.assertEqual(result["result"], "rejected")
                self.assertIn("already exists", result["reason"])

    # Duplicate plate with different spacing, in either direction
    def testDuplicatePlateSpacing(self):
        cases = [("AB12CDE", ["AB12 CDE"]), ("AB12 CDE", ["AB12CDE"]),
                 ("ab12cde", ["AB12 CDE"]), ("AB12 CDE", ["ab12 cde"]),
                 ("AB12 CDE", ["xx11 aaa", " ab12  cde "])]
        for plate, existing in cases:
            with self.subTest(plate=plate, existing=existing):
                result = register(plate=plate, existing=existing)
                self.assertEqual(result["result"], "rejected")
                self.assertIn("already exists", result["reason"])

    # The existing plates can be a list, a tuple or a set, and can be empty
    def testExistingPlatesKinds(self):
        for existing in [[], (), set(), ("ZZ99 ZZZ",), {"ZZ99 ZZZ"}]:
            with self.subTest(existing=existing):
                result = register_vehicle("AB12 CDE", VIN, 2020, 5, "car", "petrol",
                                          existing, CURRENT_YEAR)
                self.assertEqual(result["result"], "registered")

    # Invalid partitions for the existing plates: not a collection, or not all text
    def testBadExistingPlates(self):
        for existing in [None, "AB12 CDE", 5, [1234], ["AB12 CDE", None], {"a": "b"}]:
            with self.subTest(existing=existing):
                result = register_vehicle("AB12 CDE", VIN, 2020, 5, "car", "petrol",
                                          existing, CURRENT_YEAR)
                self.assertEqual(result["result"], "invalid")

    # Invalid partitions for the current year
    def testBadCurrentYear(self):
        for currentYear in [None, "2026", 2026.0, True]:
            with self.subTest(currentYear=currentYear):
                self.assertEqual(register(currentYear=currentYear)["result"], "invalid")

    # A plate that is not in the existing list is fine
    def testNewPlateIsAccepted(self):
        self.assertEqual(register(existing=["ZZ99 ZZZ"])["result"], "registered")

    # Boundary: VIN length 16, 17 and 18
    def testVinBoundary(self):
        cases = [(VIN[:16], "rejected"), (VIN, "registered"), (VIN + "X", "rejected")]
        for vin, expected in cases:
            with self.subTest(length=len(vin)):
                self.assertEqual(register(vin=vin)["result"], expected)

    # VIN that is missing, blank or not text
    def testVinNotText(self):
        for vin in [None, 12345678901234567, "", "   "]:
            with self.subTest(vin=vin):
                self.assertEqual(register(vin=vin)["result"], "invalid")

    # Spaces around a 17 character VIN do not count
    def testVinWithSpaces(self):
        self.assertEqual(register(vin=" " + VIN + " ")["result"], "registered")

    # Boundary: year 1989, 1990, this year and next year
    def testYearBoundary(self):
        cases = [(1989, "rejected"), (1990, "registered"),
                 (2026, "registered"), (2027, "rejected")]
        for year, expected in cases:
            with self.subTest(year=year):
                self.assertEqual(register(year=year)["result"], expected)

    # Year that is not a whole number
    def testYearWrongType(self):
        for year in ["2020", 2020.5, True, None]:
            with self.subTest(year=year):
                self.assertEqual(register(year=year)["result"], "invalid")

    # Boundary: seats -1, 0, 1, 9 and 10
    def testSeatsBoundary(self):
        cases = [(-1, "rejected"), (0, "rejected"), (1, "registered"),
                 (9, "registered"), (10, "rejected")]
        for seats, expected in cases:
            with self.subTest(seats=seats):
                self.assertEqual(register(seats=seats)["result"], expected)

    # Seats that are not a whole number
    def testSeatsWrongType(self):
        for seats in ["5", 4.5, True, None]:
            with self.subTest(seats=seats):
                self.assertEqual(register(seats=seats)["result"], "invalid")

    # Invalid partitions for type and fuel
    def testBadTypeAndFuel(self):
        for vehicleType in ["bus", "", None]:
            with self.subTest(vehicleType=vehicleType):
                self.assertEqual(register(vehicle_type=vehicleType)["result"], "rejected")
        for fuel in ["steam", "", None]:
            with self.subTest(fuel=fuel):
                self.assertEqual(register(fuel=fuel)["result"], "rejected")


if __name__ == "__main__":
    unittest.main()
