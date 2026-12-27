# MD9 On-the-day collection check - symbolic execution testing
# Symbolic inputs: M main renter, S account status, P physical licence,
# I ID and proof, X drink or drugs, B abusive, R restricted profession.
# The six refusal checks are independent and each adds a reason, so the full
# tree has 2^6 refused leaves. The tests take the path for each refusal on its
# own, the path with every refusal, and the two cleared paths.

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



class collectionSymbolicTests(unittest.TestCase):

    def run9(self, **changes):
        return collectionCheck(**validCheck(**changes))

    # Path 1: some answer not True/False
    def testP1NotBoolean(self):
        self.assertEqual(self.run9(restrictedProfession=None)["result"], "invalid")

    # Path 2: answers valid AND S not a known status
    def testP2BadStatus(self):
        self.assertEqual(self.run9(accountStatus="")["result"], "invalid")

    # Paths 3-8: exactly one refusal condition true
    def testP3toP8SingleRefusal(self):
        cases = [
            ("P3", {"isMainRenter": False}),
            ("P4", {"accountStatus": "banned"}),
            ("P5", {"hasPhysicalLicence": False}),
            ("P6", {"hasIdAndProof": False}),
            ("P7", {"drinkOrDrugsSuspected": True}),
            ("P8", {"abusiveOnTheDay": True}),
        ]

        for path, change in cases:
            with self.subTest(path=path):
                result = self.run9(**change)
                self.assertEqual(
                    (result["result"], len(result["reasons"])), ("refused", 1)
                )

    # Path 9: every refusal condition true
    def testP9AllRefusals(self):
        result = self.run9(isMainRenter=False, accountStatus="suspended",
                           hasPhysicalLicence=False, hasIdAndProof=False,
                           drinkOrDrugsSuspected=True, abusiveOnTheDay=True,
                           restrictedProfession=True)
        self.assertEqual((result["result"], len(result["reasons"])), ("refused", 6))
        self.assertTrue(result["reportAbusive"])

    # Path 10: no refusal AND R true
    def testP10Restricted(self):
        self.assertTrue(self.run9(restrictedProfession=True)["specialInsurance"])

    # Path 11: no refusal AND R false
    def testP11Cleared(self):
        self.assertEqual(self.run9()["reasons"], ["Cleared to collect."])


if __name__ == "__main__":
    unittest.main()
