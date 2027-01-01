# MD9 On-the-day collection check - random-based testing
# Random counter situations with a fixed seed so runs repeat

import random
import unittest

from drivers.collection import collectionCheck


def validCheck(**changes):
    details = {
        "isMainRenter": True,
        "accountStatus": "active",
        "hasPhysicalLicence": True,
        "hasIdAndProof": True,
        "drinkOrDrugsSuspected": False,
        "abusiveOnTheDay": False,
        "restrictedProfession": False,
    }
    details.update(changes)
    return details


FLAGS = ["isMainRenter", "hasPhysicalLicence", "hasIdAndProof",
         "drinkOrDrugsSuspected", "abusiveOnTheDay", "restrictedProfession"]


class collectionRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, d):
        problems = [
            not d["isMainRenter"],
            d["accountStatus"] in ("suspended", "banned"),
            not d["hasPhysicalLicence"],
            not d["hasIdAndProof"],
            d["drinkOrDrugsSuspected"],
            d["abusiveOnTheDay"],
        ]
        if any(problems):
            return "refused", sum(problems), False
        return "cleared", 1, d["restrictedProfession"]

    def testRandomSituations(self):
        for sample in range(200):
            good = {"isMainRenter": True, "hasPhysicalLicence": True,
                    "hasIdAndProof": True, "drinkOrDrugsSuspected": False,
                    "abusiveOnTheDay": False, "restrictedProfession": False}
            details = {flag: value if self.rng.random() < 0.8 else not value
                       for flag, value in good.items()}
            details["accountStatus"] = self.rng.choice(
                ["active", "active", "warning", "suspended", "banned"])

            with self.subTest(details=details):
                result = collectionCheck(**details)
                self.assertEqual(
                    (result["result"], len(result["reasons"]),
                     result["specialInsurance"]),
                    self.expected(details),
                )
                self.assertEqual(
                    result["reportAbusive"], details["abusiveOnTheDay"]
                )

    def testRandomInvalidInputs(self):
        for sample in range(50):
            field = self.rng.choice(FLAGS + ["accountStatus"])
            if field == "accountStatus":
                value = self.rng.choice([None, "", "closed", 1])
            else:
                value = self.rng.choice([None, "true", 0, 1])

            with self.subTest(field=field, value=value):
                self.assertEqual(
                    collectionCheck(**validCheck(**{field: value}))["result"],
                    "invalid",
                )


if __name__ == "__main__":
    unittest.main()
