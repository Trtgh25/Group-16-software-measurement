# MD6 Overall eligibility summary - specification-based testing
# Techniques: equivalence partitioning and decision table testing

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



class summarySpecTests(unittest.TestCase):

    def run6(self, **changes):
        return summariseEligibility(**allGood(**changes))

    # Every check approved for all cars
    def testFullyApproved(self):
        for category in ("normal", "special", " Special "):
            with self.subTest(category=category):
                result = self.run6(carCategory=category)
                self.assertEqual(result["result"], "allCars")
                self.assertTrue(result["canBook"])

    # One rejected check: rejected overall
    def testOneRejected(self):
        for field in ("ageResult", "licenceResult", "yearsResult",
                      "pointsResult", "documentsResult"):
            with self.subTest(field=field):
                result = self.run6(**{field: res("rejected", "No")})
                self.assertEqual(result["result"], "rejected")
                self.assertFalse(result["canBook"])

    # Several rejected checks: every reason listed
    def testEveryReasonListed(self):
        result = self.run6(
            ageResult=res("rejected", "Under 21"),
            pointsResult=res("rejected", "9 points"),
        )
        self.assertEqual(result["reasons"], ["Age: Under 21", "Points: 9 points"])

    # Decision table: rejected beats pending
    def testRejectedBeatsPending(self):
        result = self.run6(
            yearsResult=res("pending", "Waiting for DVLA"),
            documentsResult=res("rejected", "Old proof"),
        )
        self.assertEqual(result["result"], "rejected")

    # Pending with nothing rejected
    def testPending(self):
        result = self.run6(yearsResult=res("pending", "Waiting for DVLA"))
        self.assertEqual(result["result"], "pending")
        self.assertEqual(result["reasons"], ["Years held: Waiting for DVLA"])

    # Restricted results with a normal car: can book
    def testRestrictedNormalCar(self):
        cases = [
            {"ageResult": res("normalCarsOnly")},
            {"licenceResult": res("automaticCarsOnly")},
            {"yearsResult": res("normalCarsOnly")},
            {"pointsResult": res("normalCarsOnly")},
        ]

        for change in cases:
            with self.subTest(change=change):
                result = self.run6(**change)
                self.assertEqual(result["result"], "normalCarsOnly")
                self.assertTrue(result["canBook"])

    # Restricted with a special vehicle: cannot book that car
    def testRestrictedSpecialCar(self):
        result = self.run6(
            ageResult=res("normalCarsOnly", "Under 30"), carCategory="special"
        )
        self.assertEqual(result["result"], "normalCarsOnly")
        self.assertFalse(result["canBook"])
        self.assertIn("Age: Under 30", result["reasons"])

    # Invalid partitions: unknown results, a check with invalid input, category
    def testInvalidInputs(self):
        cases = [
            {"ageResult": res("approved")},
            {"documentsResult": res("allCars")},
            {"licenceResult": "approved"},
            {"pointsResult": None},
            {"yearsResult": {}},
            {"ageResult": res("invalid", "Bad age")},
            {"carCategory": "van"},
            {"carCategory": None},
        ]

        for change in cases:
            with self.subTest(change=change):
                result = self.run6(**change)
                self.assertEqual(result["result"], "invalid")
                self.assertFalse(result["canBook"])


if __name__ == "__main__":
    unittest.main()
