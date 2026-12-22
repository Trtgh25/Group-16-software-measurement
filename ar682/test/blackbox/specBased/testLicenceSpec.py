# MD2 Licence validity - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest
from datetime import date, datetime, timedelta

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


class licenceSpecTests(unittest.TestCase):

    # Valid partition: full manual licence, everything matches
    def testValidFullLicence(self):
        self.assertEqual(
            checkLicenceValidity(**validLicence())["result"], "approved"
        )

    # Valid partition: automatic-only licence with an automatic car
    def testAutomaticOnlyLicence(self):
        result = checkLicenceValidity(
            **validLicence(autoOnly=True, carTransmission="automatic")
        )
        self.assertEqual(result["result"], "automaticCarsOnly")

    # Invalid partition: automatic-only licence with a manual car
    def testAutomaticOnlyManualCar(self):
        result = checkLicenceValidity(**validLicence(autoOnly=True))
        self.assertEqual(result["result"], "rejected")

    # Licence type partitions: full, provisional, unknown
    def testLicenceTypes(self):
        cases = [
            ("full", "approved"),
            (" FULL ", "approved"),
            ("provisional", "rejected"),
            ("learner", "invalid"),
        ]

        for licenceType, expected in cases:
            with self.subTest(licenceType=licenceType):
                result = checkLicenceValidity(
                    **validLicence(licenceType=licenceType)
                )
                self.assertEqual(result["result"], expected)

    # Transmission partitions: manual, automatic, unknown
    def testTransmissions(self):
        cases = [
            ("manual", "approved"),
            ("Automatic", "approved"),
            ("hybrid", "invalid"),
        ]

        for transmission, expected in cases:
            with self.subTest(transmission=transmission):
                result = checkLicenceValidity(
                    **validLicence(carTransmission=transmission)
                )
                self.assertEqual(result["result"], expected)

    # Name matching ignores case and spaces at the ends
    def testNameMatching(self):
        cases = [
            ("ahmad rasool ", "approved"),
            ("Someone Else", "rejected"),
        ]

        for name, expected in cases:
            with self.subTest(name=name):
                result = checkLicenceValidity(
                    **validLicence(nameOnLicence=name)
                )
                self.assertEqual(result["result"], expected)

    # Date of birth must match exactly (boundary: one day out)
    def testDobMismatch(self):
        result = checkLicenceValidity(
            **validLicence(dobOnLicence=date(2000, 5, 2))
        )
        self.assertEqual(result["result"], "rejected")

    # Physical licence partitions: brought or digital only
    def testPhysicalLicence(self):
        result = checkLicenceValidity(**validLicence(bringsPhysical=False))
        self.assertEqual(result["result"], "rejected")

    # Boundary values: expiry the day before, on, and after the rental end
    def testExpiryBoundaries(self):
        end = date(2026, 12, 22)
        cases = [
            (end - timedelta(days=1), "rejected"),
            (end, "approved"),
            (end + timedelta(days=1), "approved"),
        ]

        for expiry, expected in cases:
            with self.subTest(expiry=expiry):
                result = checkLicenceValidity(
                    **validLicence(expiryDate=expiry)
                )
                self.assertEqual(result["result"], expected)

    # Boundary values: rental end before, on, and after the start
    def testRentalDateBoundaries(self):
        start = date(2026, 12, 20)
        cases = [
            (start - timedelta(days=1), "invalid"),
            (start, "approved"),
            (start + timedelta(days=1), "approved"),
        ]

        for end, expected in cases:
            with self.subTest(end=end):
                result = checkLicenceValidity(**validLicence(rentalEnd=end))
                self.assertEqual(result["result"], expected)

    # Invalid partition: any missing field
    def testMissingFields(self):
        for field in validLicence():
            with self.subTest(field=field):
                result = checkLicenceValidity(**validLicence(**{field: None}))
                self.assertEqual(result["result"], "invalid")

    # Invalid partition: dates given as text
    def testDatesAsText(self):
        result = checkLicenceValidity(**validLicence(expiryDate="2030-01-01"))
        self.assertEqual(result["result"], "invalid")

    # Invalid partition: date and time given instead of a date
    def testDateTimeInputs(self):
        for field in ("dobOnLicence", "expiryDate", "rentalStart", "rentalEnd"):
            with self.subTest(field=field):
                value = datetime(2026, 12, 21, 10, 30)
                result = checkLicenceValidity(**validLicence(**{field: value}))
                self.assertEqual(result["result"], "invalid")

    # Invalid partition: yes/no answers given as text or numbers
    def testYesNoAnswersMustBeTrueOrFalse(self):
        for field in ("autoOnly", "bringsPhysical"):
            for value in ("false", "true", 0, 1):
                with self.subTest(field=field, value=value):
                    result = checkLicenceValidity(
                        **validLicence(**{field: value})
                    )
                    self.assertEqual(result["result"], "invalid")

    # Invalid partition: names that are numbers, empty or only spaces
    def testNamesMustBeText(self):
        for field in ("nameOnLicence", "accountName"):
            for value in (123, "", "   "):
                with self.subTest(field=field, value=value):
                    result = checkLicenceValidity(
                        **validLicence(**{field: value})
                    )
                    self.assertEqual(result["result"], "invalid")

    # Blank names on both sides must not count as a match
    def testBothNamesBlank(self):
        result = checkLicenceValidity(
            **validLicence(nameOnLicence="", accountName="")
        )
        self.assertEqual(result["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
