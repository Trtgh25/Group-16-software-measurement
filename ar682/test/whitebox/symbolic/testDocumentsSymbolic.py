# MD5 ID and proof of address - symbolic execution testing
# Symbolic inputs: T id type, N id name, X id expiry, Q proof type,
# M proof name, R proof address, D proof date, C account name,
# H account address, E rental end, Y today. Each test covers one feasible
# path through the symbolic execution tree, with its path condition above it.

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



class documentsSymbolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkDocuments(**validDocuments(**changes))

    # Path 1: some input is None
    def testP1Missing(self):
        self.assertEqual(self.result(idType=None)["result"], "invalid")

    # Path 2: none missing AND some date not exactly a date
    def testP2NotDate(self):
        self.assertEqual(self.result(today="21/12/2026")["result"], "invalid")
        self.assertEqual(
            self.result(rentalEnd=datetime(2026, 12, 28, 10, 0))["result"],
            "invalid",
        )

    # Path 3: dates valid AND some text not non-blank text
    def testP3BadText(self):
        self.assertEqual(self.result(proofName=7)["result"], "invalid")

    # Path 4: text valid AND E < Y
    def testP4RentalEndPast(self):
        self.assertEqual(self.result(rentalEnd=date(2026, 1, 1))["result"], "invalid")

    # Path 5: E >= Y AND T not passport or ID card
    def testP5IdType(self):
        self.assertIn("passport", self.result(idType="licence")["reason"])

    # Path 6: T accepted AND X < Y
    def testP6IdExpired(self):
        self.assertIn("expired", self.result(idExpiry=date(2025, 1, 1))["reason"])

    # Path 7: X >= Y AND X < E
    def testP7IdExpiresDuring(self):
        self.assertIn(
            "before the rental ends",
            self.result(idExpiry=date(2026, 12, 27))["reason"],
        )

    # Path 8: X >= E AND N != C
    def testP8IdName(self):
        self.assertIn("photo ID does not match", self.result(idName="X Y")["reason"])

    # Path 9: N = C AND Q not accepted
    def testP9ProofType(self):
        self.assertIn("type", self.result(proofType="payslip")["reason"])

    # Path 10: Q accepted AND D > Y
    def testP10ProofFuture(self):
        self.assertIn("future", self.result(proofDate=date(2027, 1, 1))["reason"])

    # Path 11: D <= Y AND Y - D > 90 days
    def testP11ProofOld(self):
        self.assertIn("3 months", self.result(proofDate=date(2026, 6, 1))["reason"])

    # Path 12: Y - D <= 90 days AND R != H
    def testP12Address(self):
        self.assertIn("Address", self.result(proofAddress="Elsewhere")["reason"])

    # Path 13: R = H AND M != C
    def testP13ProofName(self):
        self.assertIn(
            "proof of address does not match",
            self.result(proofName="Z Z")["reason"],
        )

    # Path 14: M = C
    def testP14Approved(self):
        self.assertEqual(self.result()["result"], "approved")


if __name__ == "__main__":
    unittest.main()
