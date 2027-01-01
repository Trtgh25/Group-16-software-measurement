# MD7 Additional drivers - symbolic execution testing
# Symbolic inputs: Q requested by main renter, S main renter status,
# C current extra drivers, L licence number, V DVLA code, X existing licence
# numbers, M main renter licence, T rental started, R driver check results,
# K car category. Each test covers one feasible path through the symbolic
# execution tree, with its path condition written above it.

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



class additionalDriverSymbolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkAdditionalDriver(**validRequest(**changes))["result"]

    # Path 1: Q or T not True/False
    def testP1NotBoolean(self):
        self.assertEqual(self.result(requestedByMainRenter=None), "invalid")

    # Path 2: C not a whole number >= 0
    def testP2BadCount(self):
        self.assertEqual(self.result(currentExtraDrivers=2.0), "invalid")

    # Path 3: X not a list of text OR M blank
    def testP3BadLicences(self):
        self.assertEqual(self.result(mainRenterLicence="  "), "invalid")

    # Path 4: K not normal or special
    def testP4BadCategory(self):
        self.assertEqual(self.result(carCategory=None), "invalid")

    # Path 5: R not four known results in order
    def testP5BadChecks(self):
        self.assertEqual(
            self.result(driverCheckResults=[res("approved")] * 4), "invalid"
        )

    # Path 6: inputs valid AND Q false
    def testP6NotMainRenter(self):
        self.assertEqual(self.result(requestedByMainRenter=False), "rejected")

    # Path 7: Q true AND S not approved
    def testP7MainRenterNotApproved(self):
        self.assertEqual(self.result(mainRenterStatus="rejected"), "rejected")

    # Path 8: S approved AND C >= 3
    def testP8Full(self):
        self.assertEqual(self.result(currentExtraDrivers=5), "rejected")

    # Path 9: C < 3 AND (L or V not non-blank text)
    def testP9MissingDetails(self):
        self.assertEqual(self.result(licenceNumber=None), "invalid")

    # Path 10: L, V given AND (L = M OR L in X)
    def testP10Duplicate(self):
        self.assertEqual(self.result(licenceNumber="rasoo001231ar9xy"), "rejected")

    # Path 11: L new AND T true
    def testP11Started(self):
        self.assertEqual(self.result(rentalStarted=True), "rejected")

    # Path 12: T false AND some R not passed
    def testP12CheckFailed(self):
        checks = passChecks()
        checks[2] = res("pending")
        self.assertEqual(self.result(driverCheckResults=checks), "rejected")

    # Path 13: all R passed AND some R restricted AND K = special
    def testP13RestrictedSpecial(self):
        checks = passChecks()
        checks[2] = res("normalCarsOnly")
        self.assertEqual(
            self.result(driverCheckResults=checks, carCategory="special"), "rejected"
        )

    # Path 14: all R passed AND (no R restricted OR K = normal)
    def testP14Approved(self):
        self.assertEqual(self.result(), "approved")
        checks = passChecks()
        checks[0] = res("normalCarsOnly")
        self.assertEqual(self.result(driverCheckResults=checks), "approved")


if __name__ == "__main__":
    unittest.main()
