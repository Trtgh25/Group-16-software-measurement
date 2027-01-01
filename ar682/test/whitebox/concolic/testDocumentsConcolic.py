# MD5 ID and proof of address - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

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



class documentsConcolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkDocuments(**validDocuments(**changes))

    # C01 seed: passport and bank statement, everything matches
    # Path: none missing, real dates, text filled, end >= today, ID accepted,
    # not expired, lasts the rental, ID name matches, proof accepted,
    # not future, within 90 days, address matches, proof name matches
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "approved")

    # C02 flip "proof name matches" -> different proof name
    def testC02FlipProofName(self):
        self.assertEqual(self.result(proofName="Sam Lee")["result"], "rejected")

    # C03 flip "address matches" -> different address
    def testC03FlipAddress(self):
        self.assertIn("Address", self.result(proofAddress="3 Road")["reason"])

    # C04 flip "within 90 days" -> 91 days old
    def testC04FlipProofAge(self):
        self.assertIn("3 months", self.result(proofDate=date(2026, 9, 21))["reason"])

    # C05 flip "not future" -> dated tomorrow
    def testC05FlipProofFuture(self):
        self.assertIn("future", self.result(proofDate=date(2026, 12, 22))["reason"])

    # C06 flip "proof accepted" -> mobile phone bill
    def testC06FlipProofType(self):
        self.assertIn("type", self.result(proofType="mobile phone bill")["reason"])

    # C07 flip "ID name matches" -> different ID name
    def testC07FlipIdName(self):
        self.assertIn("photo ID does not match", self.result(idName="Sam Lee")["reason"])

    # C08 flip "lasts the rental" -> expires the day before the rental ends
    def testC08FlipIdLasts(self):
        self.assertIn(
            "before the rental ends",
            self.result(idExpiry=date(2026, 12, 27))["reason"],
        )

    # C09 flip "not expired" -> expired yesterday
    def testC09FlipIdExpired(self):
        self.assertIn("expired", self.result(idExpiry=date(2026, 12, 20))["reason"])

    # C10 flip "ID accepted" -> driving licence
    def testC10FlipIdType(self):
        self.assertIn("passport", self.result(idType="driving licence")["reason"])

    # C11 flip "end >= today" -> rental ended yesterday
    def testC11FlipRentalEnd(self):
        self.assertEqual(
            self.result(rentalEnd=date(2026, 12, 20))["result"], "invalid"
        )

    # C12 flip "text filled" -> blank account name
    def testC12FlipText(self):
        self.assertIn("as text", self.result(accountName="")["reason"])

    # C13 flip "real dates" -> proof date as a date and time
    def testC13FlipDates(self):
        self.assertIn(
            "real dates",
            self.result(proofDate=datetime(2026, 12, 1, 9, 0))["reason"],
        )

    # C14 flip "none missing" -> missing ID expiry
    def testC14FlipMissing(self):
        self.assertIn("missing", self.result(idExpiry=None)["reason"])


if __name__ == "__main__":
    unittest.main()
