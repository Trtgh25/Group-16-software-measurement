# VF6 Update vehicle mileage - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.update_mileage import update_mileage


def update(new, current=None, last=0, vehicle="car", fuel="petrol", status="available"):
    if current is None:
        current = new - 10
    return update_mileage(vehicle, fuel, status, current, new, last)


class updateMileageSpecTests(unittest.TestCase):

    # Valid partition: a normal reading after a short trip
    def testNormalUpdate(self):
        result = update_mileage("car", "petrol", "available", 20000, 20100, 15000)
        self.assertEqual(result["result"], "updated")
        self.assertEqual(result["new_reading"], 20100)
        self.assertEqual(result["suspicious"], False)
        self.assertEqual(result["service_flag"], "none")

    # Boundary: the same reading is allowed, one lower is not
    def testLowerReading(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 5000, 5000, 0)["result"], "updated")
        self.assertEqual(update_mileage("car", "petrol", "available", 5000, 4999, 0)["result"], "rejected")
        self.assertEqual(update_mileage("car", "petrol", "available", 5000, 100, 0)["result"], "rejected")

    # Boundary: a jump of 1,000 miles is fine, 1,001 is suspicious (but still saved)
    def testSuspiciousJump(self):
        cases = [(0, False), (999, False), (1000, False), (1001, True), (5000, True)]
        for jump, expected in cases:
            with self.subTest(jump=jump):
                result = update_mileage("car", "petrol", "available", 1000, 1000 + jump, 0)
                self.assertEqual(result["result"], "updated")
                self.assertEqual(result["suspicious"], expected)

    # Car: limit 10,000. Service soon is within 500 miles
    def testCarFlags(self):
        cases = [(100, "none"), (9499, "none"), (9500, "service soon"), (10000, "service soon"),
                 (10001, "service needed"), (20000, "service needed")]
        for reading, expected in cases:
            with self.subTest(reading=reading):
                self.assertEqual(update(reading)["service_flag"], expected)

    # Van: limit 7,500
    def testVanFlags(self):
        cases = [(6999, "none"), (7000, "service soon"), (7500, "service soon"), (7501, "service needed")]
        for reading, expected in cases:
            with self.subTest(reading=reading):
                self.assertEqual(update(reading, vehicle="van")["service_flag"], expected)

    # Minibus: limit 7,500 like a van (11,250 if electric)
    def testMinibusFlags(self):
        cases = [(6999, "none"), (7000, "service soon"), (7500, "service soon"), (7501, "service needed")]
        for reading, expected in cases:
            with self.subTest(reading=reading):
                self.assertEqual(update(reading, vehicle="minibus")["service_flag"], expected)
        self.assertEqual(update(11251, vehicle=" Minibus ", fuel="electric")["service_flag"], "service needed")
        self.assertEqual(update(10749, vehicle="minibus", fuel="electric")["service_flag"], "none")

    # Electric car: limit 15,000
    def testElectricCarFlags(self):
        cases = [(14499, "none"), (14500, "service soon"), (15000, "service soon"), (15001, "service needed")]
        for reading, expected in cases:
            with self.subTest(reading=reading):
                self.assertEqual(update(reading, fuel="electric")["service_flag"], expected)

    # Electric van: limit 11,250
    def testElectricVanFlags(self):
        cases = [(10749, "none"), (10750, "service soon"), (11250, "service soon"), (11251, "service needed")]
        for reading, expected in cases:
            with self.subTest(reading=reading):
                self.assertEqual(update(reading, vehicle="van", fuel="electric")["service_flag"], expected)

    # The flag counts from the last service, not from zero
    def testFlagUsesLastService(self):
        self.assertEqual(update(30000, last=25000)["service_flag"], "none")
        self.assertEqual(update(35001, last=25000)["service_flag"], "service needed")

    # Retired vehicles cannot be updated (any capitals or spaces)
    def testRetiredRejected(self):
        for status in ["retired", " Retired ", "RETIRED"]:
            with self.subTest(status=status):
                self.assertEqual(update(6000, status=status)["result"], "rejected")

    # Other statuses are fine
    def testOtherStatuses(self):
        for status in ["available", "booked", "in_maintenance", "out_of_service", None]:
            with self.subTest(status=status):
                self.assertEqual(update(6000, status=status)["result"], "updated")

    # Invalid partitions: negative, text, missing or not-a-number readings
    def testBadReadings(self):
        for bad in [-1, "5000", None, True, float("nan")]:
            with self.subTest(bad=bad):
                self.assertEqual(update_mileage("car", "petrol", "available", 1000, bad, 0)["result"], "invalid")
                self.assertEqual(update_mileage("car", "petrol", "available", bad, 2000, 0)["result"], "invalid")
                self.assertEqual(update_mileage("car", "petrol", "available", 1000, 2000, bad)["result"], "invalid")

    # Boundary: the last service reading cannot be above the current reading
    def testLastServiceAboveCurrent(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 5000, 5100, 5000)["result"], "updated")
        self.assertEqual(update_mileage("car", "petrol", "available", 5000, 5100, 5001)["result"], "invalid")

    # Invalid partition: vehicle type
    def testBadVehicle(self):
        for vehicle in ["bike", "", None, 7]:
            with self.subTest(vehicle=vehicle):
                self.assertEqual(update(6000, vehicle=vehicle)["result"], "invalid")

    # Zero readings are allowed
    def testZeroReadings(self):
        self.assertEqual(update_mileage("car", "petrol", "available", 0, 0, 0)["result"], "updated")


if __name__ == "__main__":
    unittest.main()
