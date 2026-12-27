# MD7 Additional drivers - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from drivers.additionalDriver import checkAdditionalDriver


def res(result, reason="r"):
    return {"result": result, "reason": reason}


def passChecks():
    return [res("allCars"), res("approved"), res("allCars"), res("allCars")]


def validRequest(**changes):
    details = {
        "requestedByMainRenter": True,
        "mainRenterStatus": "allCars",
        "currentExtraDrivers": 0,
        "licenceNumber": "SMITH901015JS9AB",
        "dvlaCode": "AB12CD34",
        "existingLicenceNumbers": [],
        "mainRenterLicence": "RASOO001231AR9XY",
        "rentalStarted": False,
        "driverCheckResults": passChecks(),
        "carCategory": "normal",
    }
    details.update(changes)
    return details



class additionalDriverSpecTests(unittest.TestCase):

    def result(self, **changes):
        return checkAdditionalDriver(**validRequest(**changes))["result"]

    # Valid partition: driver passes everything
    def testApproved(self):
        self.assertEqual(self.result(), "approved")

    # Only the main renter can add drivers
    def testNotMainRenter(self):
        self.assertEqual(self.result(requestedByMainRenter=False), "rejected")

    # Main renter status partitions from MD6
    def testMainRenterStatus(self):
        cases = [
            ("allCars", "approved"),
            ("normalCarsOnly", "approved"),
            ("pending", "rejected"),
            ("rejected", "rejected"),
            ("invalid", "rejected"),
        ]

        for status, expected in cases:
            with self.subTest(status=status):
                self.assertEqual(self.result(mainRenterStatus=status), expected)

    # Boundary values for the number of extra drivers already added
    def testDriverLimit(self):
        cases = [(0, "approved"), (2, "approved"), (3, "rejected"), (4, "rejected")]

        for count, expected in cases:
            with self.subTest(count=count):
                self.assertEqual(self.result(currentExtraDrivers=count), expected)

    # Missing licence number or DVLA code
    def testMissingDetails(self):
        for change in ({"licenceNumber": None}, {"licenceNumber": " "},
                       {"dvlaCode": None}, {"dvlaCode": ""}, {"dvlaCode": 123}):
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), "invalid")

    # Same person twice or the main renter adding themselves
    def testDuplicates(self):
        cases = [
            {"existingLicenceNumbers": ["SMITH901015JS9AB"]},
            {"existingLicenceNumbers": ["OTHER1", " smith901015js9ab "]},
            {"licenceNumber": "RASOO001231AR9XY"},
        ]

        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), "rejected")

    # Rental already started
    def testRentalStarted(self):
        self.assertEqual(self.result(rentalStarted=True), "rejected")

    # Driver fails any of MD1 to MD4
    def testDriverFailsChecks(self):
        for position, value in ((0, "rejected"), (1, "rejected"),
                                (2, "pending"), (3, "rejected")):
            checks = passChecks()
            checks[position] = res(value, "Failed")

            with self.subTest(position=position):
                self.assertEqual(self.result(driverCheckResults=checks), "rejected")

    # Restricted driver: normal car allowed, special vehicle not
    def testRestrictedDriver(self):
        checks = passChecks()
        checks[0] = res("normalCarsOnly")
        self.assertEqual(self.result(driverCheckResults=checks), "approved")
        self.assertEqual(
            self.result(driverCheckResults=checks, carCategory="special"), "rejected"
        )
        self.assertEqual(self.result(carCategory="special"), "approved")

    # Invalid partitions for the other inputs
    def testInvalidInputs(self):
        cases = [
            {"requestedByMainRenter": "yes"},
            {"rentalStarted": None},
            {"currentExtraDrivers": -1},
            {"currentExtraDrivers": "2"},
            {"currentExtraDrivers": True},
            {"existingLicenceNumbers": "ABC"},
            {"existingLicenceNumbers": [123]},
            {"mainRenterLicence": ""},
            {"carCategory": "van"},
            {"driverCheckResults": passChecks()[:3]},
            {"driverCheckResults": [res("maybe")] * 4},
            {"driverCheckResults": None},
        ]

        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), "invalid")


if __name__ == "__main__":
    unittest.main()
