# MD5 ID and proof of address - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime, timedelta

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



class documentsSpecTests(unittest.TestCase):

    def result(self, **changes):
        return checkDocuments(**validDocuments(**changes))["result"]

    # Valid partition: everything matches
    def testAllValid(self):
        self.assertEqual(self.result(), "approved")

    # Photo ID partitions: passport, ID card, driving licence, other
    def testIdTypes(self):
        cases = [
            ("passport", "approved"),
            ("National ID Card", "approved"),
            ("driving licence", "rejected"),
            ("library card", "rejected"),
        ]

        for idType, expected in cases:
            with self.subTest(idType=idType):
                self.assertEqual(self.result(idType=idType), expected)

    # Boundary values: ID expiry around today and around the rental end
    def testIdExpiryBoundaries(self):
        end = date(2026, 12, 28)
        cases = [
            (TODAY - timedelta(days=1), "rejected"),
            (end - timedelta(days=1), "rejected"),
            (end, "approved"),
            (end + timedelta(days=1), "approved"),
        ]

        for expiry, expected in cases:
            with self.subTest(expiry=expiry):
                self.assertEqual(self.result(idExpiry=expiry), expected)

    # Proof of address partitions: accepted types and mobile phone bill
    def testProofTypes(self):
        cases = [
            ("bank statement", "approved"),
            ("Utility Bill", "approved"),
            ("gas bill", "approved"),
            ("electricity bill", "approved"),
            ("water bill", "approved"),
            ("landline bill", "approved"),
            ("council tax bill", "approved"),
            ("lease agreement", "approved"),
            ("mobile phone bill", "rejected"),
        ]

        for proofType, expected in cases:
            with self.subTest(proofType=proofType):
                self.assertEqual(self.result(proofType=proofType), expected)

    # Boundary values: proof dated tomorrow, today, 90 and 91 days ago
    def testProofDateBoundaries(self):
        cases = [
            (TODAY + timedelta(days=1), "rejected"),
            (TODAY, "approved"),
            (TODAY - timedelta(days=90), "approved"),
            (TODAY - timedelta(days=91), "rejected"),
        ]

        for proofDate, expected in cases:
            with self.subTest(proofDate=proofDate):
                self.assertEqual(self.result(proofDate=proofDate), expected)

    # Name and address matching ignores case and extra spaces
    def testMatching(self):
        cases = [
            ({"idName": "  ahmad   RASOOL "}, "approved"),
            ({"idName": "Someone Else"}, "rejected"),
            ({"proofName": "A Rasool"}, "rejected"),
            ({"proofAddress": "1 university road,  leicester le1 7rh"}, "approved"),
            ({"proofAddress": "2 University Road, Leicester LE1 7RH"}, "rejected"),
        ]

        for change, expected in cases:
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), expected)

    # Invalid partition: any missing field
    def testMissingFields(self):
        for field in validDocuments():
            with self.subTest(field=field):
                self.assertEqual(self.result(**{field: None}), "invalid")

    # Invalid partition: dates as text or date-times, text as numbers or blank
    def testBadTypes(self):
        cases = [
            {"idExpiry": "2030-06-01"},
            {"proofDate": datetime(2026, 12, 1, 9, 0)},
            {"today": datetime(2026, 12, 21, 9, 0)},
            {"idName": 123},
            {"proofAddress": "   "},
            {"accountName": ""},
        ]

        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), "invalid")

    # Boundary: rental ending yesterday, today
    def testRentalEndBoundary(self):
        self.assertEqual(self.result(rentalEnd=TODAY - timedelta(days=1)), "invalid")
        self.assertEqual(self.result(rentalEnd=TODAY), "approved")


if __name__ == "__main__":
    unittest.main()
