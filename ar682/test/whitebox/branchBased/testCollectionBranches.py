# MD9 On-the-day collection check - branch-based testing
# One test per decision outcome so every branch is taken at least once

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



class collectionBranchTests(unittest.TestCase):

    def reasons(self, **changes):
        return collectionCheck(**validCheck(**changes))["reasons"]

    # Branch 1 true: an answer is not True or False
    def testNotBoolean(self):
        self.assertEqual(
            self.reasons(drinkOrDrugsSuspected="no"),
            ["Every answer must be yes or no."],
        )

    # Branch 2 true: unknown account status
    def testBadStatus(self):
        self.assertEqual(
            self.reasons(accountStatus="frozen"),
            ["Account status must come from the account status check."],
        )

    # Branches 3 to 8 true together: every refusal reason
    def testAllRefusals(self):
        self.assertEqual(
            self.reasons(isMainRenter=False, accountStatus="Suspended",
                         hasPhysicalLicence=False, hasIdAndProof=False,
                         drinkOrDrugsSuspected=True, abusiveOnTheDay=True),
            [
                "The person collecting is not the main renter.",
                "The account is suspended.",
                "The physical driving licence was not shown.",
                "Photo ID or proof of address was not shown.",
                "Drink or drugs suspected.",
                "Abusive, threatening or violent behaviour.",
            ],
        )

    # Branch 9 false and branch 10 true: restricted profession
    def testRestrictedProfession(self):
        self.assertEqual(
            self.reasons(restrictedProfession=True),
            ["Cleared. Special insurance conditions apply."],
        )

    # Branches 3 to 10 false: cleared
    def testCleared(self):
        self.assertEqual(self.reasons(), ["Cleared to collect."])


if __name__ == "__main__":
    unittest.main()
