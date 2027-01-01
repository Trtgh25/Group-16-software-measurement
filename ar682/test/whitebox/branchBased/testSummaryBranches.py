# MD6 Overall eligibility summary - branch-based testing
# One test per decision outcome so every branch is taken at least once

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



class summaryBranchTests(unittest.TestCase):

    def run6(self, **changes):
        return summariseEligibility(**allGood(**changes))

    # Branch 1 true via the text operand: category not text
    def testCategoryNotText(self):
        self.assertEqual(self.run6(carCategory=1)["result"], "invalid")

    # Branch 1 true via the value operand: unknown category
    def testUnknownCategory(self):
        self.assertEqual(self.run6(carCategory="bus")["result"], "invalid")

    # Branch 2 true via the dict operand: a check is not a result
    def testCheckNotDict(self):
        self.assertEqual(
            self.run6(pointsResult="allCars")["reasons"],
            ["Points check gave an unknown result."],
        )

    # Branch 2 true via the value operand: unknown result for that check
    def testUnknownValue(self):
        self.assertEqual(
            self.run6(licenceResult=res("allCars"))["reasons"],
            ["Licence check gave an unknown result."],
        )

    # Branch 3 true: a check had invalid input
    def testCheckInvalid(self):
        self.assertEqual(
            self.run6(documentsResult=res("invalid", "Missing"))["reasons"],
            ["Documents: Missing"],
        )

    # Branch 4 true: a check rejected
    def testRejected(self):
        self.assertEqual(
            self.run6(ageResult=res("rejected", "Under 21"))["result"], "rejected"
        )

    # Branch 5 true: a check pending
    def testPending(self):
        self.assertEqual(
            self.run6(yearsResult=res("pending", "DVLA"))["result"], "pending"
        )

    # Branch 6 true: no restrictions
    def testAllCars(self):
        self.assertEqual(self.run6()["result"], "allCars")

    # Branch 6 false and branch 7 true: restricted with a special car
    def testRestrictedSpecial(self):
        self.assertFalse(
            self.run6(ageResult=res("normalCarsOnly"), carCategory="special")["canBook"]
        )

    # Branch 6 false and branch 7 false: restricted with a normal car
    def testRestrictedNormal(self):
        self.assertTrue(self.run6(pointsResult=res("normalCarsOnly"))["canBook"])


if __name__ == "__main__":
    unittest.main()
