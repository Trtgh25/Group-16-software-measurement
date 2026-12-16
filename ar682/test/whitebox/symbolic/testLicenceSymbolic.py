# MD2 Licence validity - symbolic execution testing
# Each input is a symbolic value (T type, A autoOnly, C transmission,
# N licence name, M account name, D licence DOB, B account DOB, P physical,
# E expiry, S start, F end). Each test covers one feasible path through the
# symbolic execution tree, with its path condition written above it.

import unittest
from datetime import date

from drivers.licence import checkLicenceValidity


def validLicence(**changes):
    details = {
        "licenceType": "full",
        "autoOnly": False,
        "carTransmission": "manual",
        "nameOnLicence": "Ahmad Rasool",
        "accountName": "Ahmad Rasool",
        "dobOnLicence": date(2000, 5, 1),
        "accountDob": date(2000, 5, 1),
        "bringsPhysical": True,
        "expiryDate": date(2030, 1, 1),
        "rentalStart": date(2026, 12, 20),
        "rentalEnd": date(2026, 12, 22),
    }
    details.update(changes)
    return details


class licenceSymbolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkLicenceValidity(**validLicence(**changes))

    # Path 1: some input is None
    def testP1Missing(self):
        self.assertEqual(self.result(licenceType=None)["result"], "invalid")

    # Path 2: none missing AND some date input is not a date
    def testP2NotDate(self):
        self.assertEqual(self.result(accountDob="2000-05-01")["result"], "invalid")

    # Path 3: dates valid AND F < S
    def testP3EndBeforeStart(self):
        self.assertEqual(
            self.result(rentalEnd=date(2026, 12, 1))["result"], "invalid"
        )

    # Path 4: F >= S AND C not in {manual, automatic}
    def testP4BadTransmission(self):
        self.assertEqual(self.result(carTransmission="x")["result"], "invalid")

    # Path 5: C valid AND T = provisional
    def testP5Provisional(self):
        self.assertEqual(
            self.result(licenceType="provisional")["result"], "rejected"
        )

    # Path 6: C valid AND T not provisional AND T != full
    def testP6UnknownType(self):
        self.assertEqual(self.result(licenceType="foreign")["result"], "invalid")

    # Path 7: T = full AND N != M
    def testP7NameMismatch(self):
        self.assertIn(
            "Name", self.result(accountName="Different")["reason"]
        )

    # Path 8: T = full AND N = M AND D != B
    def testP8DobMismatch(self):
        self.assertIn(
            "Date of birth",
            self.result(dobOnLicence=date(1999, 1, 1))["reason"],
        )

    # Path 9: N = M AND D = B AND P is false
    def testP9NotPhysical(self):
        self.assertIn("physical", self.result(bringsPhysical=False)["reason"])

    # Path 10: P true AND E < F
    def testP10Expired(self):
        self.assertIn(
            "expires", self.result(expiryDate=date(2026, 12, 1))["reason"]
        )

    # Path 11: E >= F AND A true AND C = manual
    def testP11AutoOnlyManual(self):
        self.assertEqual(self.result(autoOnly=True)["result"], "rejected")

    # Path 12: E >= F AND A true AND C = automatic
    def testP12AutoOnlyAutomatic(self):
        self.assertEqual(
            self.result(autoOnly=True, carTransmission="automatic")["result"],
            "automaticCarsOnly",
        )

    # Path 13: E >= F AND A false
    def testP13Approved(self):
        self.assertEqual(self.result()["result"], "approved")


if __name__ == "__main__":
    unittest.main()
