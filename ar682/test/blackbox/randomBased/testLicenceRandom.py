# MD2 Licence validity - random-based testing
# Random licence details with a fixed seed so runs repeat

import random
import unittest
from datetime import date, datetime, timedelta

from drivers.licence import checkLicenceValidity


class licenceRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)
        self.dob = date(1995, 3, 14)

    def randomDetails(self):
        start = date(2026, 1, 1) + timedelta(days=self.rng.randint(0, 365))
        end = start + timedelta(days=self.rng.randint(0, 30))
        expiry = end + timedelta(days=self.rng.randint(-60, 60))

        return {
            "licenceType": "full",
            "autoOnly": self.rng.choice([True, False]),
            "carTransmission": self.rng.choice(["manual", "automatic"]),
            "nameOnLicence": "Sam Lee",
            "accountName": "Sam Lee",
            "dobOnLicence": self.dob,
            "accountDob": self.dob,
            "bringsPhysical": True,
            "expiryDate": expiry,
            "rentalStart": start,
            "rentalEnd": end,
        }

    def expected(self, details):
        if details["expiryDate"] < details["rentalEnd"]:
            return "rejected"
        if details["autoOnly"]:
            if details["carTransmission"] == "manual":
                return "rejected"
            return "automaticCarsOnly"
        return "approved"

    def testRandomDatesAndTransmissions(self):
        for sample in range(100):
            details = self.randomDetails()

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkLicenceValidity(**details)["result"],
                    self.expected(details),
                )

    def testRandomRentalEndBeforeStart(self):
        for sample in range(30):
            details = self.randomDetails()
            details["rentalEnd"] = details["rentalStart"] - timedelta(
                days=self.rng.randint(1, 30)
            )

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkLicenceValidity(**details)["result"], "invalid"
                )

    def testRandomMissingField(self):
        for sample in range(30):
            details = self.randomDetails()
            details[self.rng.choice(list(details))] = None

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkLicenceValidity(**details)["result"], "invalid"
                )

    def testRandomRejectionReasons(self):
        changes = [
            {"licenceType": "provisional"},
            {"nameOnLicence": "Someone Else"},
            {"dobOnLicence": date(1990, 1, 1)},
            {"bringsPhysical": False},
        ]

        for sample in range(30):
            details = self.randomDetails()
            details["expiryDate"] = details["rentalEnd"] + timedelta(days=365)
            details.update(self.rng.choice(changes))

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkLicenceValidity(**details)["result"], "rejected"
                )

    def testRandomBadValues(self):
        changes = [
            {"licenceType": "learner"},
            {"carTransmission": "electric"},
            {"expiryDate": "2030-01-01"},
            {"rentalEnd": datetime(2026, 6, 1, 9, 0)},
            {"autoOnly": "false"},
            {"bringsPhysical": 0},
            {"nameOnLicence": 12345},
            {"accountName": "   "},
        ]

        for sample in range(60):
            details = self.randomDetails()
            details.update(self.rng.choice(changes))

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkLicenceValidity(**details)["result"], "invalid"
                )


if __name__ == "__main__":
    unittest.main()
