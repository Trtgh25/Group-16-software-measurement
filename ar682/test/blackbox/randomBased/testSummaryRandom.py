# MD6 Overall eligibility summary - random-based testing
# Random combinations of check results with a fixed seed so runs repeat

import random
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


OPTIONS = {
    "ageResult": ["allCars", "normalCarsOnly", "rejected"],
    "licenceResult": ["approved", "automaticCarsOnly", "rejected"],
    "yearsResult": ["allCars", "normalCarsOnly", "pending", "rejected"],
    "pointsResult": ["allCars", "normalCarsOnly", "rejected"],
    "documentsResult": ["approved", "rejected"],
}


class summaryRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, values, category):
        if "rejected" in values:
            return "rejected", False
        if "pending" in values:
            return "pending", False
        if any(v in ("normalCarsOnly", "automaticCarsOnly") for v in values):
            return "normalCarsOnly", category == "normal"
        return "allCars", True

    def testRandomCombinations(self):
        for sample in range(200):
            picks = {field: self.rng.choice(options)
                     for field, options in OPTIONS.items()}
            category = self.rng.choice(["normal", "special"])
            details = {field: res(value) for field, value in picks.items()}

            with self.subTest(picks=picks, category=category):
                result = summariseEligibility(carCategory=category, **details)
                self.assertEqual(
                    (result["result"], result["canBook"]),
                    self.expected(list(picks.values()), category),
                )

    def testRandomUnknownResults(self):
        for sample in range(40):
            field = self.rng.choice(list(OPTIONS))
            value = self.rng.choice([
                res("maybe"), res("invalid"), "allCars", None, 5, {},
            ])

            with self.subTest(field=field, value=value):
                result = summariseEligibility(**allGood(**{field: value}))
                self.assertEqual(result["result"], "invalid")

    def testRandomBadCategory(self):
        for sample in range(20):
            category = self.rng.choice(["van", "", "SUV", 3, None])

            with self.subTest(category=category):
                result = summariseEligibility(**allGood(carCategory=category))
                self.assertEqual(result["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
