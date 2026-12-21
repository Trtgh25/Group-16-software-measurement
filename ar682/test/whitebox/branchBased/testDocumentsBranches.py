# MD5 ID and proof of address - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, datetime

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



class documentsBranchTests(unittest.TestCase):

    def reason(self, **changes):
        return checkDocuments(**validDocuments(**changes))["reason"]

    # Branch 1 true: a field is missing
    def testMissing(self):
        self.assertEqual(self.reason(proofType=None), "Document details are missing.")

    # Branch 2 true: a date is a date and time
    def testNotDate(self):
        self.assertEqual(
            self.reason(idExpiry=datetime(2030, 6, 1, 9, 0)),
            "Dates must be real dates.",
        )

    # Branch 3 true: a text field is blank
    def testBlankText(self):
        self.assertEqual(
            self.reason(accountAddress=" "),
            "Document details must be filled in as text.",
        )

    # Branch 4 true: rental end before today
    def testRentalEndPast(self):
        self.assertEqual(
            self.reason(rentalEnd=date(2026, 12, 20)),
            "Rental end must not be before today.",
        )

    # Branch 5 true: photo ID type not accepted
    def testIdType(self):
        self.assertEqual(
            self.reason(idType="driving licence"),
            "Photo ID must be a passport or national ID card.",
        )

    # Branch 6 true: photo ID expired
    def testIdExpired(self):
        self.assertEqual(
            self.reason(idExpiry=date(2026, 12, 1)), "Photo ID has expired."
        )

    # Branch 7 true: photo ID expires during the rental
    def testIdExpiresDuringRental(self):
        self.assertEqual(
            self.reason(idExpiry=date(2026, 12, 25)),
            "Photo ID expires before the rental ends.",
        )

    # Branch 8 true: name on ID does not match
    def testIdName(self):
        self.assertEqual(
            self.reason(idName="Other Person"),
            "Name on photo ID does not match the account.",
        )

    # Branch 9 true: proof type not accepted
    def testProofType(self):
        self.assertEqual(
            self.reason(proofType="mobile phone bill"),
            "Proof of address type is not accepted.",
        )

    # Branch 10 true: proof dated in the future
    def testProofFuture(self):
        self.assertEqual(
            self.reason(proofDate=date(2026, 12, 22)),
            "Proof of address is dated in the future.",
        )

    # Branch 11 true: proof older than 3 months
    def testProofOld(self):
        self.assertEqual(
            self.reason(proofDate=date(2026, 9, 1)),
            "Proof of address is older than 3 months.",
        )

    # Branch 12 true: address does not match
    def testAddress(self):
        self.assertEqual(
            self.reason(proofAddress="5 Other Street"),
            "Address on proof does not match the account.",
        )

    # Branch 13 true: name on proof does not match
    def testProofName(self):
        self.assertEqual(
            self.reason(proofName="Other Person"),
            "Name on proof of address does not match the account.",
        )

    # Every decision false: documents accepted
    def testApproved(self):
        self.assertEqual(self.reason(), "Documents accepted.")


if __name__ == "__main__":
    unittest.main()
