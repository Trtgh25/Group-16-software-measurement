# MD5 ID and proof of address - random-based testing
# Random document details with a fixed seed so runs repeat

import random
import unittest
from datetime import date, timedelta

from drivers.documents import checkDocuments

TODAY = date(2026, 12, 21)


def validDocuments(**changes):
    details = {
        "idType": "passport",
        "idName": "Ahmad Rasool",
        "idExpiry": date(2030, 6, 1),
        "proofType": "bank statement",
        "proofName": "Ahmad Rasool",
        "proofAddress": "1 University Road, Leicester LE1 7RH",
        "proofDate": date(2026, 12, 1),
        "accountName": "Ahmad Rasool",
        "accountAddress": "1 University Road, Leicester LE1 7RH",
        "rentalEnd": date(2026, 12, 28),
        "today": TODAY,
    }
    details.update(changes)
    return details


ID_TYPES = ["passport", "national id card", "driving licence", "student card"]
PROOF_TYPES = ["bank statement", "utility bill", "council tax bill",
               "lease agreement", "mobile phone bill", "letter"]


class documentsRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, d):
        if d["idType"] not in ("passport", "national id card"):
            return "rejected"
        if d["idExpiry"] < d["rentalEnd"]:
            return "rejected"
        if d["proofType"] in ("mobile phone bill", "letter"):
            return "rejected"
        if d["proofDate"] > TODAY:
            return "rejected"
        if (TODAY - d["proofDate"]).days > 90:
            return "rejected"
        return "approved"

    def testRandomDocuments(self):
        for sample in range(200):
            end = TODAY + timedelta(days=self.rng.randint(0, 30))
            details = validDocuments(
                idType=self.rng.choice(ID_TYPES),
                proofType=self.rng.choice(PROOF_TYPES),
                rentalEnd=end,
                idExpiry=end + timedelta(days=self.rng.randint(-60, 400)),
                proofDate=TODAY - timedelta(days=self.rng.randint(-10, 150)),
            )

            with self.subTest(sample=sample):
                self.assertEqual(
                    checkDocuments(**details)["result"], self.expected(details)
                )

    def testRandomMismatches(self):
        changes = [
            {"idName": "Sam Lee"},
            {"proofName": "Sam Lee"},
            {"proofAddress": "9 High Street, Leicester LE1 1AA"},
        ]

        for sample in range(30):
            change = self.rng.choice(changes)

            with self.subTest(change=change, sample=sample):
                self.assertEqual(
                    checkDocuments(**validDocuments(**change))["result"],
                    "rejected",
                )

    def testRandomInvalidInputs(self):
        fields = list(validDocuments())

        for sample in range(60):
            field = self.rng.choice(fields)
            if field in ("idExpiry", "proofDate", "rentalEnd", "today"):
                value = self.rng.choice([None, "2026-12-21", 20261221])
            else:
                value = self.rng.choice([None, "", "   ", 42])

            with self.subTest(field=field, value=value):
                self.assertEqual(
                    checkDocuments(**validDocuments(**{field: value}))["result"],
                    "invalid",
                )

    def testRandomRentalEndInPast(self):
        for sample in range(20):
            end = TODAY - timedelta(days=self.rng.randint(1, 365))

            with self.subTest(end=end):
                self.assertEqual(
                    checkDocuments(**validDocuments(rentalEnd=end))["result"],
                    "invalid",
                )


if __name__ == "__main__":
    unittest.main()
