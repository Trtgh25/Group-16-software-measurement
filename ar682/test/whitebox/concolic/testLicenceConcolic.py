# MD2 Licence validity - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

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


class licenceConcolicTests(unittest.TestCase):

    def result(self, **changes):
        return checkLicenceValidity(**validLicence(**changes))

    # C01 seed: the valid licence above
    # Path: none missing, real dates, yes/no answers are booleans, names are
    # text, end >= start, transmission valid, full, names match, DOB match,
    # physical, expiry >= end, not autoOnly
    def testC01Seed(self):
        self.assertEqual(self.result()["result"], "approved")

    # C02 flip "not autoOnly" -> autoOnly with manual car
    def testC02FlipAutoOnly(self):
        self.assertEqual(self.result(autoOnly=True)["result"], "rejected")

    # C03 from C02 flip "car is manual" -> automatic car
    def testC03FlipManual(self):
        self.assertEqual(
            self.result(autoOnly=True, carTransmission="automatic")["result"],
            "automaticCarsOnly",
        )

    # C04 flip "expiry >= end" -> expiry one day before the end
    def testC04FlipExpiry(self):
        self.assertIn(
            "expires", self.result(expiryDate=date(2026, 12, 21))["reason"]
        )

    # C05 flip "physical" -> not physical
    def testC05FlipPhysical(self):
        self.assertIn("physical", self.result(bringsPhysical=False)["reason"])

    # C06 flip "DOB match" -> DOB differs
    def testC06FlipDob(self):
        self.assertIn(
            "Date of birth", self.result(accountDob=date(2000, 5, 2))["reason"]
        )

    # C07 flip "names match" -> names differ
    def testC07FlipName(self):
        self.assertIn("Name", self.result(nameOnLicence="A Rasool")["reason"])

    # C08 flip "type is full" -> neither full nor provisional
    def testC08FlipFull(self):
        self.assertEqual(self.result(licenceType="unknown")["result"], "invalid")

    # C09 flip "not provisional" -> provisional
    def testC09FlipProvisional(self):
        self.assertEqual(
            self.result(licenceType="provisional")["result"], "rejected"
        )

    # C10 flip "transmission valid" -> invalid transmission
    def testC10FlipTransmission(self):
        self.assertIn(
            "transmission", self.result(carTransmission="semi")["reason"]
        )

    # C11 flip "end >= start" -> end before start
    def testC11FlipRentalDates(self):
        self.assertIn(
            "before rental start",
            self.result(rentalEnd=date(2026, 12, 19))["reason"],
        )

    # C12 flip "names are text" -> blank account name
    def testC12FlipNamesText(self):
        self.assertIn("Names", self.result(accountName="")["reason"])

    # C13 flip "yes/no answers are booleans" -> physical given as text
    def testC13FlipBooleans(self):
        self.assertIn(
            "yes or no", self.result(bringsPhysical="false")["reason"]
        )

    # C14 flip "real dates" -> a date and time instead of a date
    def testC14FlipRealDates(self):
        self.assertIn(
            "real dates",
            self.result(rentalEnd=datetime(2026, 12, 22, 9, 0))["reason"],
        )

    # C15 flip "none missing" -> a missing field
    def testC15FlipMissing(self):
        self.assertIn("missing", self.result(bringsPhysical=None)["reason"])


if __name__ == "__main__":
    unittest.main()
