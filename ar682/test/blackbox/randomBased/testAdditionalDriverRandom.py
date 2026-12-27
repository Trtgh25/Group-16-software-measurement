# MD7 Additional drivers - random-based testing
# Random requests with a fixed seed so runs repeat

import random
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


OPTIONS = [
    ["allCars", "normalCarsOnly", "rejected"],
    ["approved", "automaticCarsOnly", "rejected"],
    ["allCars", "normalCarsOnly", "pending", "rejected"],
    ["allCars", "normalCarsOnly", "rejected"],
]


class additionalDriverRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, d):
        values = [check["result"] for check in d["driverCheckResults"]]
        if not d["requestedByMainRenter"]:
            return "rejected"
        if d["mainRenterStatus"] not in ("allCars", "normalCarsOnly"):
            return "rejected"
        if d["currentExtraDrivers"] >= 3:
            return "rejected"
        if d["rentalStarted"]:
            return "rejected"
        if any(v in ("rejected", "pending") for v in values):
            return "rejected"
        restricted = any(v in ("normalCarsOnly", "automaticCarsOnly") for v in values)
        if restricted and d["carCategory"] == "special":
            return "rejected"
        return "approved"

    def testRandomRequests(self):
        for sample in range(200):
            details = validRequest(
                requestedByMainRenter=self.rng.random() < 0.9,
                mainRenterStatus=self.rng.choice(
                    ["allCars", "normalCarsOnly", "pending", "rejected"]),
                currentExtraDrivers=self.rng.randint(0, 4),
                rentalStarted=self.rng.random() < 0.2,
                driverCheckResults=[res(self.rng.choice(o)) for o in OPTIONS],
                carCategory=self.rng.choice(["normal", "special"]),
            )

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkAdditionalDriver(**details)["result"], self.expected(details)
                )

    def testRandomDuplicates(self):
        for sample in range(30):
            others = ["DRV" + str(self.rng.randint(100, 999)) for _ in range(2)]
            details = validRequest(
                licenceNumber=self.rng.choice(others + ["RASOO001231AR9XY"]),
                existingLicenceNumbers=others,
            )

            with self.subTest(sample=sample):
                self.assertEqual(checkAdditionalDriver(**details)["result"], "rejected")

    def testRandomInvalidInputs(self):
        changes = [
            {"requestedByMainRenter": 1},
            {"rentalStarted": "no"},
            {"currentExtraDrivers": -5},
            {"currentExtraDrivers": 1.5},
            {"existingLicenceNumbers": None},
            {"existingLicenceNumbers": [None]},
            {"mainRenterLicence": None},
            {"carCategory": 2},
            {"carCategory": "lorry"},
            {"driverCheckResults": []},
            {"driverCheckResults": ["allCars"] * 4},
            {"licenceNumber": ""},
            {"dvlaCode": None},
        ]

        for sample in range(60):
            change = self.rng.choice(changes)

            with self.subTest(change=change, sample=sample):
                self.assertEqual(
                    checkAdditionalDriver(**validRequest(**change))["result"], "invalid"
                )


if __name__ == "__main__":
    unittest.main()
