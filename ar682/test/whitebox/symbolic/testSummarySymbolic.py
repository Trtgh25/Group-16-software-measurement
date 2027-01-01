# MD6 Overall eligibility summary - symbolic execution testing
# Symbolic inputs: R1..R5 the results of MD1 to MD5, K car category.
# Each test covers one feasible path through the symbolic execution tree,
# with its path condition written above it.

import unittest

from drivers.summary import summariseEligibility


def res(result, reason="r"):
    return {"result": result, "reason": reason}


def allGood(**changes):
    details = {
        "ageResult": res("allCars", "Age ok"),
        "licenceResult": res("approved", "Licence ok"),
        "yearsResult": res("allCars", "Years ok"),
        "pointsResult": res("allCars", "Points ok"),
        "documentsResult": res("approved", "Documents ok"),
        "carCategory": "normal",
    }
    details.update(changes)
    return details



class summarySymbolicTests(unittest.TestCase):

    def run6(self, **changes):
        return summariseEligibility(**allGood(**changes))

    # Path 1: K not normal or special
    def testP1BadCategory(self):
        self.assertEqual(self.run6(carCategory="lorry")["result"], "invalid")

    # Path 2: K valid AND some Ri not a known result for its check
    def testP2UnknownResult(self):
        self.assertEqual(self.run6(ageResult=res("yes"))["result"], "invalid")

    # Path 3: all Ri known AND some Ri = invalid
    def testP3CheckInvalid(self):
        self.assertEqual(self.run6(pointsResult=res("invalid"))["result"], "invalid")

    # Path 4: no Ri invalid AND some Ri = rejected
    def testP4Rejected(self):
        self.assertEqual(self.run6(licenceResult=res("rejected"))["result"], "rejected")

    # Path 5: no Ri rejected AND some Ri = pending
    def testP5Pending(self):
        self.assertEqual(self.run6(yearsResult=res("pending"))["result"], "pending")

    # Path 6: no Ri pending AND no Ri restricted
    def testP6AllCars(self):
        result = self.run6()
        self.assertEqual((result["result"], result["canBook"]), ("allCars", True))

    # Path 7: some Ri restricted AND K = special
    def testP7RestrictedSpecial(self):
        result = self.run6(
            licenceResult=res("automaticCarsOnly"), carCategory="special"
        )
        self.assertEqual(
            (result["result"], result["canBook"]), ("normalCarsOnly", False)
        )

    # Path 8: some Ri restricted AND K = normal
    def testP8RestrictedNormal(self):
        result = self.run6(yearsResult=res("normalCarsOnly"))
        self.assertEqual(
            (result["result"], result["canBook"]), ("normalCarsOnly", True)
        )


if __name__ == "__main__":
    unittest.main()
