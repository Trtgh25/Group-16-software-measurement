# VF6 Update vehicle mileage - symbolic execution testing
# Symbolic inputs: V vehicle type, F fuel, S status, C current reading, N new reading,
# L reading at last service. I is the service interval (10000 car, 7500 van, times 1.5 if F is electric)
# and R = I - (N - L) is the miles left before the limit.
# Each test covers one feasible path of the symbolic execution tree, with its path condition above it.

import unittest

from fleet.update_mileage import update_mileage


class updateMileageSymbolicTests(unittest.TestCase):

    # P1: V not in (car, van, minibus)
    def testP1BadVehicle(self):
        self.assertEqual(update_mileage("bike", "petrol", "available", 10, 20, 0)["result"], "invalid")

    # P2: V valid AND (C, N or L is not a number OR is negative)
    def testP2BadReadings(self):
        self.assertEqual(update_mileage("car", "petrol", "available", -1, 20, 0)["result"], "invalid")
        self.assertEqual(update_mileage("car", "petrol", "available", 10, "x", 0)["result"], "invalid")
        self.assertEqual(update_mileage("car", "petrol", "available", 10, 20, None)["result"], "invalid")

    # P3: readings ok AND L > C
    def testP3LastAboveCurrent(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 10, 20, 15)["result"], "invalid")

    # P4: L <= C AND S = retired
    def testP4Retired(self):
        self.assertEqual(update_mileage("car", "petrol", "retired", 10, 20, 0)["result"], "rejected")

    # P5: S != retired AND N < C
    def testP5Lower(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 50, 20, 0)["result"], "rejected")

    # V = minibus uses I = 7500, the same as a van
    def testMinibusLimit(self):
        self.assertEqual(update_mileage("minibus", "petrol", "available", 7600, 7700, 0)["service_flag"], "service needed")

    # P6: N >= C AND F != electric AND R < 0
    def testP6NotElectricNeeded(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 10200, 10300, 0)["service_flag"], "service needed")

    # P7: F != electric AND 0 <= R <= 500
    def testP7NotElectricSoon(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 9600, 9700, 0)["service_flag"], "service soon")

    # P8: F != electric AND R > 500
    def testP8NotElectricNone(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 1000, 1100, 0)["service_flag"], "none")

    # P9: F = electric AND R < 0
    def testP9ElectricNeeded(self):
        self.assertEqual(update_mileage("car", "electric", "available", 15100, 15200, 0)["service_flag"], "service needed")

    # P10: F = electric AND 0 <= R <= 500
    def testP10ElectricSoon(self):
        self.assertEqual(update_mileage("car", "electric", "available", 14600, 14700, 0)["service_flag"], "service soon")

    # P11: F = electric AND R > 500
    def testP11ElectricNone(self):
        self.assertEqual(update_mileage("car", "electric", "available", 9800, 9900, 0)["service_flag"], "none")


if __name__ == "__main__":
    unittest.main()
