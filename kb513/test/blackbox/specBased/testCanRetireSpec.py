# VF9 Retire a vehicle - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.can_retire import can_retire


def retire(age=5, mileage=50000, fuel="petrol", repair=1000, value=10000,
           status="available", bookings=False):
    return can_retire(age, mileage, fuel, repair, value, status, bookings)


class canRetireSpecTests(unittest.TestCase):

    # Valid partition: a healthy vehicle should be kept
    def testKeep(self):
        result = retire()
        self.assertEqual(result["result"], "keep")
        self.assertEqual(result["reason"], "No retirement rule applies.")

    # Boundary: older than 12 years
    def testAgeBoundary(self):
        cases = [(11, "keep"), (12, "keep"), (12.01, "retire"), (13, "retire"), (30, "retire")]
        for age, expected in cases:
            with self.subTest(age=age):
                self.assertEqual(retire(age=age)["result"], expected)

    # Boundary: over 150,000 miles
    def testMileageBoundary(self):
        cases = [(149999, "keep"), (150000, "keep"), (150001, "retire"), (300000, "retire")]
        for mileage, expected in cases:
            with self.subTest(mileage=mileage):
                self.assertEqual(retire(mileage=mileage)["result"], expected)

    # Electric vehicles get a higher mileage limit (200,000)
    def testElectricMileage(self):
        cases = [(150001, "keep"), (200000, "keep"), (200001, "retire")]
        for mileage, expected in cases:
            with self.subTest(mileage=mileage):
                self.assertEqual(retire(mileage=mileage, fuel="electric")["result"], expected)
        self.assertEqual(retire(mileage=150001, fuel=" Electric ")["result"], "keep")
        self.assertEqual(retire(mileage=150001, fuel="diesel")["result"], "retire")

    # Boundary: repair cost more than 60% of the value (value 10,000 so 6,000 is exactly 60%)
    def testRepairBoundary(self):
        cases = [(0, "keep"), (5999, "keep"), (6000, "keep"), (6001, "retire"), (20000, "retire")]
        for repair, expected in cases:
            with self.subTest(repair=repair):
                self.assertEqual(retire(repair=repair)["result"], expected)

    # The reason says which rule caused the result
    # Boundary with pennies: exactly 60% must be kept, one penny more must be retired
    # (regression test: 6000.09 on 10000.15 used to be wrongly retired because of float rounding)
    def testRepairBoundaryPennies(self):
        cases = [(6000.08, "keep"), (6000.09, "keep"), (6000.10, "retire"), (6000.11, "retire")]
        for repair, expected in cases:
            with self.subTest(repair=repair):
                self.assertEqual(retire(repair=repair, value=10000.15)["result"], expected)
        self.assertEqual(retire(repair=0.6, value=1)["result"], "keep")
        self.assertEqual(retire(repair=0.61, value=1)["result"], "retire")

    def testReasonShowsRule(self):
        self.assertIn("12 years", retire(age=13)["reason"])
        self.assertIn("150000 miles", retire(mileage=160000)["reason"])
        self.assertIn("200000 miles", retire(mileage=210000, fuel="electric")["reason"])
        self.assertIn("60%", retire(repair=9000)["reason"])

    # More than one rule at once
    def testSeveralRules(self):
        result = retire(age=15, mileage=200000, repair=9000)
        self.assertEqual(result["result"], "retire")
        for text in ["12 years", "miles", "60%"]:
            self.assertIn(text, result["reason"])

    # Already retired is rejected (any capitals or spaces)
    def testAlreadyRetired(self):
        for status in ["retired", " Retired ", "RETIRED"]:
            with self.subTest(status=status):
                self.assertEqual(retire(status=status)["result"], "rejected")

    # Other statuses are fine
    def testOtherStatuses(self):
        for status in ["available", "booked", "in_maintenance", "out_of_service", None]:
            with self.subTest(status=status):
                self.assertEqual(retire(status=status, age=20)["result"], "retire")

    # Open bookings (current or future) stop the retirement, even if a rule says retire
    def testOpenBookings(self):
        self.assertEqual(retire(bookings=True)["result"], "rejected")
        self.assertEqual(retire(bookings=True, age=30)["result"], "rejected")

    # Already retired is checked before bookings
    def testRetiredBeforeBookings(self):
        self.assertEqual(retire(status="retired", bookings=True)["reason"], "Vehicle is already retired.")

    # Invalid partitions: numbers
    def testBadNumbers(self):
        for bad in [-1, "5", None, True, float("nan")]:
            with self.subTest(bad=bad):
                self.assertEqual(retire(age=bad)["result"], "invalid")
                self.assertEqual(retire(mileage=bad)["result"], "invalid")
                self.assertEqual(retire(repair=bad)["result"], "invalid")

    # Boundary: market value must be above 0
    def testMarketValue(self):
        for value in [0, -100, "9000", None, True]:
            with self.subTest(value=value):
                self.assertEqual(retire(value=value)["result"], "invalid")
        self.assertEqual(retire(value=1, repair=0)["result"], "keep")

    # Invalid partition: open bookings must be True or False
    def testBadBookingsFlag(self):
        for flag in [None, "yes", 1, 0]:
            with self.subTest(flag=flag):
                self.assertEqual(retire(bookings=flag)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
