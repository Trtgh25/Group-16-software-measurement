# MD2 Licence validity - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest
from datetime import date, datetime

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


class licenceBranchTests(unittest.TestCase):

    def reason(self, **changes):
        return checkLicenceValidity(**validLicence(**changes))["reason"]

    # Branch 1 true: a field is missing
    def testMissing(self):
        self.assertEqual(
            self.reason(accountName=None), "Licence details are missing."
        )

    # Branch 2 true: a date is not a date
    def testNotADate(self):
        self.assertEqual(
            self.reason(rentalStart="2026-12-20"), "Dates must be real dates."
        )

    # Branch 2 true: a date and time is not accepted as a date
    def testDateTimeNotADate(self):
        self.assertEqual(
            self.reason(rentalEnd=datetime(2026, 12, 22, 9, 0)),
            "Dates must be real dates.",
        )

    # Branch 3 true: automatic only is not True or False
    def testAutoOnlyNotBoolean(self):
        self.assertEqual(
            self.reason(autoOnly="false"),
            "Automatic only and physical licence must be yes or no.",
        )

    # Branch 3 true: physical licence answer is not True or False
    def testPhysicalNotBoolean(self):
        self.assertEqual(
            self.reason(bringsPhysical="false"),
            "Automatic only and physical licence must be yes or no.",
        )

    # Branch 4 true: a name is not text
    def testNameNotText(self):
        self.assertEqual(
            self.reason(nameOnLicence=123), "Names must be filled in as text."
        )

    # Branch 4 true: a name is blank
    def testNameBlank(self):
        self.assertEqual(
            self.reason(accountName="  "), "Names must be filled in as text."
        )

    # Branch 5 true: rental end before start
    def testEndBeforeStart(self):
        self.assertEqual(
            self.reason(rentalEnd=date(2026, 12, 19)),
            "Rental end must not be before rental start.",
        )

    # Branch 6 true: unknown transmission
    def testUnknownTransmission(self):
        self.assertEqual(
            self.reason(carTransmission="cvt"),
            "Car transmission must be manual or automatic.",
        )

    # Branch 7 true: provisional licence
    def testProvisional(self):
        self.assertEqual(
            self.reason(licenceType="provisional"),
            "Provisional licences are not accepted.",
        )

    # Branch 8 true: unknown licence type
    def testUnknownType(self):
        self.assertEqual(self.reason(licenceType="other"), "Unknown licence type.")

    # Branch 9 true: name mismatch
    def testNameMismatch(self):
        self.assertEqual(
            self.reason(nameOnLicence="Other Person"),
            "Name on licence does not match the account.",
        )

    # Branch 10 true: date of birth mismatch
    def testDobMismatch(self):
        self.assertEqual(
            self.reason(accountDob=date(2001, 5, 1)),
            "Date of birth on licence does not match the account.",
        )

    # Branch 11 true: no physical licence
    def testNoPhysical(self):
        self.assertEqual(
            self.reason(bringsPhysical=False),
            "A physical licence must be shown at collection.",
        )

    # Branch 12 true: expires before the rental ends
    def testExpiresTooSoon(self):
        self.assertEqual(
            self.reason(expiryDate=date(2026, 12, 21)),
            "Licence expires before the rental ends.",
        )

    # Branch 13 true and branch 14 true: automatic-only with a manual car
    def testAutoOnlyManual(self):
        self.assertEqual(
            self.reason(autoOnly=True),
            "Automatic-only licence cannot drive a manual car.",
        )

    # Branch 13 true and branch 14 false: automatic-only with an automatic car
    def testAutoOnlyAutomatic(self):
        result = checkLicenceValidity(
            **validLicence(autoOnly=True, carTransmission="automatic")
        )
        self.assertEqual(result["result"], "automaticCarsOnly")

    # Every decision false: licence approved
    def testApproved(self):
        self.assertEqual(
            checkLicenceValidity(**validLicence())["result"], "approved"
        )


if __name__ == "__main__":
    unittest.main()
