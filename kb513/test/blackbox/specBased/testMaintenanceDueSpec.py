# VF5 Check if maintenance is due - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, timedelta

from fleet.maintenance_due import maintenance_due

TODAY = date(2026, 12, 21)


def ago(days):
    return TODAY - timedelta(days=days)


def due(vehicle="car", fuel="petrol", miles=1000, since=30):
    return maintenance_due(vehicle, fuel, miles, ago(since), TODAY)["result"]


class maintenanceDueSpecTests(unittest.TestCase):

    # Cars: every 10,000 miles. Due soon is within 500 miles, critical is over 2,000 past
    def testCarMileage(self):
        cases = [(0, "OK"), (9499, "OK"), (9500, "due soon"), (10000, "due soon"),
                 (10001, "overdue"), (12000, "overdue"), (12001, "critical"), (50000, "critical")]
        for miles, expected in cases:
            with self.subTest(miles=miles):
                self.assertEqual(due("car", miles=miles), expected)

    # Vans: every 7,500 miles
    def testVanMileage(self):
        cases = [(0, "OK"), (6999, "OK"), (7000, "due soon"), (7500, "due soon"),
                 (7501, "overdue"), (9500, "overdue"), (9501, "critical")]
        for miles, expected in cases:
            with self.subTest(miles=miles):
                self.assertEqual(due("van", miles=miles), expected)

    # Minibuses are serviced like vans: every 7,500 miles (11,250 if electric)
    def testMinibusMileage(self):
        cases = [(6999, "OK"), (7000, "due soon"), (7500, "due soon"), (7501, "overdue"),
                 (9500, "overdue"), (9501, "critical")]
        for miles, expected in cases:
            with self.subTest(miles=miles):
                self.assertEqual(due("minibus", miles=miles), expected)
        self.assertEqual(due(" Minibus ", "electric", miles=11251), "overdue")
        self.assertEqual(due("minibus", "electric", miles=10749), "OK")

    # Electric cars get a longer interval (15,000 miles)
    def testElectricCarMileage(self):
        cases = [(10001, "OK"), (14499, "OK"), (14500, "due soon"), (15000, "due soon"),
                 (15001, "overdue"), (17000, "overdue"), (17001, "critical")]
        for miles, expected in cases:
            with self.subTest(miles=miles):
                self.assertEqual(due("car", "electric", miles=miles), expected)

    # Electric vans get a longer interval too (11,250 miles)
    def testElectricVanMileage(self):
        cases = [(10749, "OK"), (10750, "due soon"), (11250, "due soon"),
                 (11251, "overdue"), (13250, "overdue"), (13251, "critical")]
        for miles, expected in cases:
            with self.subTest(miles=miles):
                self.assertEqual(due("van", "electric", miles=miles), expected)

    # Other fuels use the normal interval, and text is tidied
    def testFuelsAndTidyText(self):
        for fuel in ["petrol", "diesel", "hybrid", None, ""]:
            with self.subTest(fuel=fuel):
                self.assertEqual(due("car", fuel, miles=10001), "overdue")
        self.assertEqual(due(" CAR ", " Electric ", miles=10001), "OK")

    # Time: due 12 months (365 days) after the last service. Due soon is within 14 days
    def testTimeBoundaries(self):
        cases = [(0, "OK"), (350, "OK"), (351, "due soon"), (365, "due soon"),
                 (366, "overdue"), (1000, "overdue")]
        for since, expected in cases:
            with self.subTest(since=since):
                self.assertEqual(due(miles=1000, since=since), expected)

    # If mileage and time disagree, the worse result is used
    def testWorseOfTheTwo(self):
        cases = [(1000, 366, "overdue"), (10001, 0, "overdue"), (12001, 0, "critical"),
                 (12001, 366, "critical"), (9500, 366, "overdue"), (10001, 351, "overdue"),
                 (9500, 351, "due soon"), (0, 0, "OK")]
        for miles, since, expected in cases:
            with self.subTest(miles=miles, since=since):
                self.assertEqual(due(miles=miles, since=since), expected)

    # Invalid partitions: vehicle type
    def testBadVehicle(self):
        for vehicle in ["bike", "", None, 5]:
            with self.subTest(vehicle=vehicle):
                self.assertEqual(due(vehicle), "invalid")

    # Invalid partitions: miles
    def testBadMiles(self):
        for miles in [-1, "5000", None, True, float("nan")]:
            with self.subTest(miles=miles):
                self.assertEqual(due(miles=miles), "invalid")

    # Invalid partitions: dates
    def testBadDates(self):
        self.assertEqual(maintenance_due("car", "petrol", 100, "2026-01-01", TODAY)["result"], "invalid")
        self.assertEqual(maintenance_due("car", "petrol", 100, None, TODAY)["result"], "invalid")
        self.assertEqual(maintenance_due("car", "petrol", 100, ago(5), None)["result"], "invalid")
        self.assertEqual(due(since=-1), "invalid")

    # Boundary: service done today is fine
    def testServiceToday(self):
        self.assertEqual(due(miles=0, since=0), "OK")


if __name__ == "__main__":
    unittest.main()
