# MD7 Additional drivers - branch-based testing
# One test per decision outcome so every branch is taken at least once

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



class additionalDriverBranchTests(unittest.TestCase):

    def reasons(self, **changes):
        return checkAdditionalDriver(**validRequest(**changes))["reasons"]

    # Branch 1 true: a yes/no answer is not True or False
    def testNotBoolean(self):
        self.assertEqual(
            self.reasons(rentalStarted="no"), ["Yes/no answers must be True or False."]
        )

    # Branch 2 true: extra driver count is not a whole number of 0 or more
    def testBadCount(self):
        self.assertEqual(
            self.reasons(currentExtraDrivers=-1),
            ["Number of extra drivers must be a whole number of 0 or more."],
        )

    # Branch 3 true: existing licence numbers are not text
    def testBadLicenceList(self):
        self.assertEqual(
            self.reasons(existingLicenceNumbers=[1]),
            ["Licence numbers already on the booking must be text."],
        )

    # Branch 4 true: unknown car category
    def testBadCategory(self):
        self.assertEqual(
            self.reasons(carCategory="bus"), ["Car category must be normal or special."]
        )

    # Branch 5 true: driver checks are not four known results
    def testBadChecks(self):
        self.assertEqual(
            self.reasons(driverCheckResults="none"),
            ["Driver checks must be the MD1 to MD4 results in order."],
        )

    # Branch 6 true: not the main renter
    def testNotMainRenter(self):
        self.assertEqual(
            self.reasons(requestedByMainRenter=False),
            ["Only the main renter can add extra drivers."],
        )

    # Branch 7 true: main renter not approved
    def testMainRenterNotApproved(self):
        self.assertEqual(
            self.reasons(mainRenterStatus="pending"),
            ["The main renter must be approved first."],
        )

    # Branch 8 true: already 3 extra drivers
    def testFull(self):
        self.assertEqual(
            self.reasons(currentExtraDrivers=3),
            ["The booking already has 3 extra drivers."],
        )

    # Branch 9 true: licence number or DVLA code missing
    def testMissingDetails(self):
        self.assertEqual(
            self.reasons(dvlaCode=" "),
            ["Licence number and DVLA check code are needed."],
        )

    # Branch 10 true: driver already on the booking
    def testDuplicate(self):
        self.assertEqual(
            self.reasons(existingLicenceNumbers=["SMITH901015JS9AB"]),
            ["This driver is already on the booking."],
        )

    # Branch 11 true: rental already started
    def testStarted(self):
        self.assertEqual(
            self.reasons(rentalStarted=True),
            ["Drivers cannot be added after the rental has started."],
        )

    # Branch 12 true: a driver check failed
    def testCheckFailed(self):
        checks = passChecks()
        checks[3] = res("rejected", "9 or more penalty points.")
        self.assertEqual(
            self.reasons(driverCheckResults=checks),
            ["Points: 9 or more penalty points."],
        )

    # Branch 13 true: restricted driver and special vehicle
    def testRestrictedSpecial(self):
        checks = passChecks()
        checks[1] = res("automaticCarsOnly")
        self.assertEqual(
            self.reasons(driverCheckResults=checks, carCategory="special"),
            ["This driver is approved for normal cars only."],
        )

    # Branch 13 false: driver approved
    def testApproved(self):
        self.assertEqual(self.reasons(), ["Extra driver approved."])


if __name__ == "__main__":
    unittest.main()
