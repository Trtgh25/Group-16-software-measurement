# VF9 Retire a vehicle - symbolic execution testing
# Symbolic inputs: A age, M mileage, F fuel, R repair cost, V market value, S status, B open bookings.
# L is the mileage limit (150000, or 200000 when F is electric).
# P1 to P5 stop early. After that the three retirement rules (age, mileage, repair cost) can each
# be true or false, which gives 8 paths P6 to P13.

import unittest

from fleet.can_retire import can_retire


class canRetireSymbolicTests(unittest.TestCase):

    # P1: A, M or R is not a number, or is negative
    def testP1BadNumbers(self):
        self.assertEqual(can_retire(-1, 100, "petrol", 100, 5000, "available", False)["result"], "invalid")
        self.assertEqual(can_retire(5, "x", "petrol", 100, 5000, "available", False)["result"], "invalid")
        self.assertEqual(can_retire(5, 100, "petrol", None, 5000, "available", False)["result"], "invalid")

    # P2: numbers ok AND (V is not a number OR V <= 0)
    def testP2BadValue(self):
        self.assertEqual(can_retire(5, 100, "petrol", 100, 0, "available", False)["result"], "invalid")
        self.assertEqual(can_retire(5, 100, "petrol", 100, "5", "available", False)["result"], "invalid")

    # P3: V > 0 AND B is not a bool
    def testP3BadFlag(self):
        self.assertEqual(can_retire(5, 100, "petrol", 100, 5000, "available", None)["result"], "invalid")

    # P4: B is a bool AND S = retired
    def testP4Retired(self):
        self.assertEqual(can_retire(5, 100, "petrol", 100, 5000, "retired", False)["result"], "rejected")

    # P5: S != retired AND B is true
    def testP5Bookings(self):
        self.assertEqual(can_retire(5, 100, "petrol", 100, 5000, "booked", True)["result"], "rejected")

    # P6 to P13: every combination of the three rules
    # age rule: A > 12, mileage rule: M > L, repair rule: R * 10 > V * 6
    def testP6toP13(self):
        number = 6
        for ageRule in [False, True]:
            for mileageRule in [False, True]:
                for repairRule in [False, True]:
                    age = 15 if ageRule else 5
                    mileage = 160000 if mileageRule else 50000
                    repair = 7000 if repairRule else 1000
                    with self.subTest(path="P" + str(number)):
                        result = can_retire(age, mileage, "petrol", repair, 10000, "available", False)
                        self.assertEqual(result["result"], "retire" if (ageRule or mileageRule or repairRule) else "keep")
                        self.assertEqual("12 years" in result["reason"], ageRule)
                        self.assertEqual("miles" in result["reason"], mileageRule)
                        self.assertEqual("60%" in result["reason"], repairRule)
                    number += 1

    # P6 and P7 again at the exact edge of the repair rule, using pennies:
    # R * 10 = V * 6 is false for the rule (keep), and one penny more makes it true (retire)
    def testRepairRuleEdgeInPennies(self):
        self.assertEqual(can_retire(5, 50000, "petrol", 6000.09, 10000.15, "available", False)["result"], "keep")
        self.assertEqual(can_retire(5, 50000, "petrol", 6000.10, 10000.15, "available", False)["result"], "retire")

    # The mileage rule when L is 200000 (F is electric)
    def testElectricLimit(self):
        self.assertEqual(can_retire(5, 160000, "electric", 100, 10000, "available", False)["result"], "keep")
        self.assertEqual(can_retire(5, 210000, "electric", 100, 10000, "available", False)["result"], "retire")


if __name__ == "__main__":
    unittest.main()
