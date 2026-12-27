# VF5 Check if maintenance is due - symbolic execution testing
# Symbolic inputs: V vehicle type, F fuel, M miles since service, L last service date, T today.
# I is the service interval (10000 car, 7500 van, times 1.5 if F is electric).
# O = M - I (miles over) and Q = days past the due date (T - (L + 365 days)).
# Paths P1 to P3 stop early with "invalid". After that the mileage part has 4 outcomes
# (A to D) and the time part has 3 outcomes (x, y, z), which gives 12 paths P4 to P15.

import unittest
from datetime import date, timedelta

from fleet.maintenance_due import maintenance_due

TODAY = date(2026, 12, 21)


def ago(days):
    return TODAY - timedelta(days=days)


# mileage outcomes for a petrol car
MILES = {"A": 1000,     # O < -500       -> OK
         "B": 9800,     # -500 <= O <= 0 -> due soon
         "C": 11000,    # 0 < O <= 2000  -> overdue
         "D": 13000}    # O > 2000       -> critical

# time outcomes
DAYS = {"x": 30,        # Q < -14        -> OK
        "y": 360,       # -14 <= Q <= 0  -> due soon
        "z": 400}       # Q > 0          -> overdue


class maintenanceDueSymbolicTests(unittest.TestCase):

    # P1: V not in (car, van, minibus)
    def testP1BadVehicle(self):
        self.assertEqual(maintenance_due("bike", "petrol", 100, ago(5), TODAY)["result"], "invalid")

    # P2: V valid AND (M not a number OR M < 0)
    def testP2BadMiles(self):
        self.assertEqual(maintenance_due("car", "petrol", "x", ago(5), TODAY)["result"], "invalid")
        self.assertEqual(maintenance_due("car", "petrol", -1, ago(5), TODAY)["result"], "invalid")

    # P3: M ok AND (L or T not a date OR L > T)
    def testP3BadDates(self):
        self.assertEqual(maintenance_due("car", "petrol", 100, "x", TODAY)["result"], "invalid")
        self.assertEqual(maintenance_due("car", "petrol", 100, ago(5), None)["result"], "invalid")
        self.assertEqual(maintenance_due("car", "petrol", 100, ago(-5), TODAY)["result"], "invalid")

    # P4 to P15: every pairing of a mileage outcome and a time outcome, result is the worse one
    def testP4toP15(self):
        order = ["OK", "due soon", "overdue", "critical"]
        byMiles = {"A": "OK", "B": "due soon", "C": "overdue", "D": "critical"}
        byTime = {"x": "OK", "y": "due soon", "z": "overdue"}
        number = 4
        for m in "ABCD":
            for d in "xyz":
                want = max(byMiles[m], byTime[d], key=order.index)
                with self.subTest(path="P" + str(number), miles=m, time=d):
                    result = maintenance_due("car", "petrol", MILES[m], ago(DAYS[d]), TODAY)
                    self.assertEqual(result["result"], want)
                number += 1

    # V = minibus uses the same interval as a van (I = 7500)
    def testMinibusInterval(self):
        for miles, want in [(1000, "OK"), (7200, "due soon"), (8000, "overdue"), (10000, "critical")]:
            with self.subTest(miles=miles):
                self.assertEqual(maintenance_due("minibus", "petrol", miles, ago(30), TODAY)["result"], want)

    # Same four mileage outcomes when I is bigger (F is electric van, I = 11250)
    def testElectricVanInterval(self):
        for miles, want in [(5000, "OK"), (10800, "due soon"), (12000, "overdue"), (14000, "critical")]:
            with self.subTest(miles=miles):
                self.assertEqual(maintenance_due("van", "electric", miles, ago(30), TODAY)["result"], want)


if __name__ == "__main__":
    unittest.main()
