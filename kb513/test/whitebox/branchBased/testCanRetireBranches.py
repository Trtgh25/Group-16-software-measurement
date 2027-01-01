# VF9 Retire a vehicle - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.can_retire import can_retire


def retire(age=5, mileage=50000, fuel="petrol", repair=1000, value=10000,
           status="available", bookings=False):
    return can_retire(age, mileage, fuel, repair, value, status, bookings)


class canRetireBranchTests(unittest.TestCase):

    # Branch 1 true via the first operand: age is bad
    def testBadAge(self):
        self.assertEqual(retire(age=-1)["reason"], "Age, mileage and repair cost must be 0 or more.")

    # Branch 1 true via the second operand: mileage is bad
    def testBadMileage(self):
        self.assertEqual(retire(mileage="lots")["result"], "invalid")

    # Branch 1 true via the third operand: repair cost is bad
    def testBadRepair(self):
        self.assertEqual(retire(repair=None)["result"], "invalid")

    # Branch 2 true via the first operand: market value is not a number
    def testValueNotNumber(self):
        self.assertEqual(retire(value="1000")["reason"], "Market value must be more than 0.")

    # Branch 2 true via the second operand: market value is 0
    def testValueZero(self):
        self.assertEqual(retire(value=0)["result"], "invalid")

    # Branch 3 true: open bookings flag is not True or False
    def testBadFlag(self):
        self.assertEqual(retire(bookings="no")["reason"], "Open bookings must be True or False.")

    # Branch 4 true: retired
    def testRetired(self):
        self.assertEqual(retire(status="retired")["reason"], "Vehicle is already retired.")

    # Branch 5 true: open bookings
    def testBookings(self):
        self.assertEqual(retire(bookings=True)["reason"], "Vehicle has current or future bookings.")

    # Electric branch true and false
    def testElectric(self):
        self.assertEqual(retire(mileage=180000, fuel="electric")["result"], "keep")
        self.assertEqual(retire(mileage=180000, fuel="petrol")["result"], "retire")

    # Age rule true and false
    def testAgeRule(self):
        self.assertEqual(retire(age=13)["reason"], "Older than 12 years.")
        self.assertEqual(retire(age=12)["result"], "keep")

    # Mileage rule true and false
    def testMileageRule(self):
        self.assertEqual(retire(mileage=160000)["reason"], "Mileage is over 150000 miles.")
        self.assertEqual(retire(mileage=150000)["result"], "keep")

    # Repair rule true and false
    def testRepairRule(self):
        self.assertEqual(retire(repair=7000)["reason"], "Repair cost is more than 60% of its value.")
        self.assertEqual(retire(repair=6000)["result"], "keep")

    # Repair rule at exactly 60% with pennies (regression test for float rounding)
    def testRepairRulePennies(self):
        self.assertEqual(retire(repair=6000.09, value=10000.15)["result"], "keep")
        self.assertEqual(retire(repair=6000.10, value=10000.15)["result"], "retire")

    # Final branch: some rule applies, or none does
    def testRulesOrNone(self):
        self.assertEqual(retire(age=14)["result"], "retire")
        self.assertEqual(retire()["result"], "keep")


if __name__ == "__main__":
    unittest.main()
