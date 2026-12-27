# MD7 Additional drivers - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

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



class additionalDriverConcolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkAdditionalDriver(**validRequest(**changes))

    # C01 seed: main renter adds a new driver who passes every check, normal car
    # Path: inputs valid, Q true, S approved, C < 3, L and V given, L new,
    # T false, all R passed, no R restricted
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "approved")

    # C02 flip "no R restricted" -> licence automatic only, special car
    def testC02FlipRestricted(self):
        checks = passChecks()
        checks[1] = res("automaticCarsOnly")
        self.assertEqual(
            self.result(driverCheckResults=checks, carCategory="special")["result"],
            "rejected",
        )

    # C03 flip "all R passed" -> age rejected
    def testC03FlipPassed(self):
        checks = passChecks()
        checks[0] = res("rejected", "Under 21")
        self.assertEqual(
            self.result(driverCheckResults=checks)["reasons"], ["Age: Under 21"]
        )

    # C04 flip "T false" -> rental started
    def testC04FlipStarted(self):
        self.assertEqual(self.result(rentalStarted=True)["result"], "rejected")

    # C05 flip "L new" -> already on the booking
    def testC05FlipNew(self):
        self.assertEqual(
            self.result(existingLicenceNumbers=["SMITH901015JS9AB"])["result"],
            "rejected",
        )

    # C06 flip "L and V given" -> DVLA code missing
    def testC06FlipDetails(self):
        self.assertEqual(self.result(dvlaCode=None)["result"], "invalid")

    # C07 flip "C < 3" -> 3 drivers already
    def testC07FlipCount(self):
        self.assertEqual(self.result(currentExtraDrivers=3)["result"], "rejected")

    # C08 flip "S approved" -> main renter pending
    def testC08FlipStatus(self):
        self.assertEqual(self.result(mainRenterStatus="pending")["result"], "rejected")

    # C09 flip "Q true" -> not the main renter
    def testC09FlipMainRenter(self):
        self.assertEqual(
            self.result(requestedByMainRenter=False)["result"], "rejected"
        )

    # C10 flip "R valid" -> only three check results
    def testC10FlipChecks(self):
        self.assertEqual(
            self.result(driverCheckResults=passChecks()[:3])["result"], "invalid"
        )

    # C11 flip "K valid" -> car category "van"
    def testC11FlipCategory(self):
        self.assertEqual(self.result(carCategory="van")["result"], "invalid")

    # C12 flip "X and M valid" -> existing licence numbers as text
    def testC12FlipLicences(self):
        self.assertEqual(
            self.result(existingLicenceNumbers="ABC")["result"], "invalid"
        )

    # C13 flip "C valid" -> negative count
    def testC13FlipCount(self):
        self.assertEqual(self.result(currentExtraDrivers=-2)["result"], "invalid")

    # C14 flip "Q, T booleans" -> rental started given as text
    def testC14FlipBooleans(self):
        self.assertEqual(self.result(rentalStarted="false")["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
