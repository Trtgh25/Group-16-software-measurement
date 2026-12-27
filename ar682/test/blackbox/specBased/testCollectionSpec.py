# MD9 On-the-day collection check - specification-based testing
# Techniques: equivalence partitioning and decision table testing

import unittest

from drivers.collection import collectionCheck


def validCheck(**changes):
    details = {
        "isMainRenter": True,
        "accountStatus": "active",
        "hasPhysicalLicence": True,
        "hasIdAndProof": True,
        "drinkOrDrugsSuspected": False,
        "abusiveOnTheDay": False,
        "restrictedProfession": False,
    }
    details.update(changes)
    return details



class collectionSpecTests(unittest.TestCase):

    def run9(self, **changes):
        return collectionCheck(**validCheck(**changes))

    # Everything passes: cleared
    def testCleared(self):
        result = self.run9()
        self.assertEqual(result["result"], "cleared")
        self.assertFalse(result["specialInsurance"])

    # Account status partitions from MD8
    def testAccountStatuses(self):
        cases = [("active", "cleared"), ("Warning", "cleared"),
                 ("suspended", "refused"), ("banned", "refused")]

        for status, expected in cases:
            with self.subTest(status=status):
                self.assertEqual(self.run9(accountStatus=status)["result"], expected)

    # Each refusal reason on its own
    def testSingleRefusals(self):
        cases = [
            {"isMainRenter": False},
            {"hasPhysicalLicence": False},
            {"hasIdAndProof": False},
            {"drinkOrDrugsSuspected": True},
            {"abusiveOnTheDay": True},
        ]

        for change in cases:
            with self.subTest(change=change):
                result = self.run9(**change)
                self.assertEqual(result["result"], "refused")
                self.assertEqual(len(result["reasons"]), 1)

    # A refusal lists every reason
    def testEveryReasonListed(self):
        result = self.run9(isMainRenter=False, accountStatus="banned",
                           hasPhysicalLicence=False, hasIdAndProof=False,
                           drinkOrDrugsSuspected=True, abusiveOnTheDay=True)
        self.assertEqual(len(result["reasons"]), 6)

    # Abusive on the day is flagged for the account status check
    def testReportAbusiveFlag(self):
        self.assertTrue(self.run9(abusiveOnTheDay=True)["reportAbusive"])
        self.assertFalse(self.run9(hasIdAndProof=False)["reportAbusive"])

    # Restricted profession: cleared with special insurance, unless refused
    def testRestrictedProfession(self):
        cleared = self.run9(restrictedProfession=True)
        self.assertEqual(cleared["result"], "cleared")
        self.assertTrue(cleared["specialInsurance"])
        refused = self.run9(restrictedProfession=True, hasPhysicalLicence=False)
        self.assertEqual(refused["result"], "refused")
        self.assertFalse(refused["specialInsurance"])

    # Invalid partitions: any answer missing or not yes/no, unknown status
    def testInvalidInputs(self):
        for field in validCheck():
            with self.subTest(field=field):
                self.assertEqual(self.run9(**{field: None})["result"], "invalid")
        for change in ({"hasIdAndProof": "yes"}, {"isMainRenter": 1},
                       {"accountStatus": "closed"}, {"accountStatus": 3}):
            with self.subTest(change=change):
                self.assertEqual(self.run9(**change)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
