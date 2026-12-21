# MD6 Overall eligibility summary - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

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



class summaryConcolicTests(unittest.TestCase):

    def run6(self, **changes):
        return summariseEligibility(**allGood(**changes))

    # C01 seed: every check passes, normal car
    # Path: category valid, all results known, none invalid, none rejected,
    # none pending, none restricted
    def testC01Seed(self):
        self.assertEqual(self.run6()["result"], "allCars")

    # C02 flip "none restricted" -> age normalCarsOnly (normal car)
    def testC02FlipRestricted(self):
        self.assertTrue(self.run6(ageResult=res("normalCarsOnly"))["canBook"])

    # C03 from C02 flip "category is normal" -> special
    def testC03FlipCategory(self):
        self.assertFalse(
            self.run6(ageResult=res("normalCarsOnly"), carCategory="special")["canBook"]
        )

    # C04 flip "none pending" -> years pending
    def testC04FlipPending(self):
        self.assertEqual(self.run6(yearsResult=res("pending"))["result"], "pending")

    # C05 flip "none rejected" -> documents rejected
    def testC05FlipRejected(self):
        self.assertEqual(
            self.run6(documentsResult=res("rejected"))["result"], "rejected"
        )

    # C06 flip "none invalid" -> licence invalid
    def testC06FlipInvalid(self):
        self.assertEqual(self.run6(licenceResult=res("invalid"))["result"], "invalid")

    # C07 flip "all results known" -> points result missing
    def testC07FlipKnown(self):
        self.assertIn(
            "unknown", self.run6(pointsResult=None)["reasons"][0]
        )

    # C08 flip "category valid" -> category "minibus"
    def testC08FlipCategoryValid(self):
        self.assertIn(
            "Car category", self.run6(carCategory="minibus")["reasons"][0]
        )


if __name__ == "__main__":
    unittest.main()
