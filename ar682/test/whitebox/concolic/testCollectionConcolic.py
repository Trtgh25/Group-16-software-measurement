# MD9 On-the-day collection check - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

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



class collectionConcolicTests(unittest.TestCase):

    def run9(self, **changes):
        return collectionCheck(**validCheck(**changes))

    # C01 seed: main renter, active account, licence, ID and proof shown,
    # nothing suspected, not abusive, not a restricted profession
    def testC01Seed(self):
        self.assertEqual(self.run9()["result"], "cleared")

    # C02 flip "not restricted" -> restricted profession
    def testC02FlipRestricted(self):
        self.assertTrue(self.run9(restrictedProfession=True)["specialInsurance"])

    # C03 flip "not abusive" -> abusive on the day
    def testC03FlipAbusive(self):
        self.assertTrue(self.run9(abusiveOnTheDay=True)["reportAbusive"])

    # C04 flip "nothing suspected" -> drink or drugs suspected
    def testC04FlipDrink(self):
        self.assertEqual(self.run9(drinkOrDrugsSuspected=True)["result"], "refused")

    # C05 flip "ID and proof shown" -> not shown
    def testC05FlipId(self):
        self.assertEqual(self.run9(hasIdAndProof=False)["result"], "refused")

    # C06 flip "licence shown" -> not shown
    def testC06FlipLicence(self):
        self.assertEqual(self.run9(hasPhysicalLicence=False)["result"], "refused")

    # C07 flip "account not blocked" -> suspended
    def testC07FlipStatus(self):
        self.assertEqual(self.run9(accountStatus="suspended")["result"], "refused")

    # C08 flip "main renter" -> someone else collecting
    def testC08FlipMainRenter(self):
        self.assertEqual(self.run9(isMainRenter=False)["result"], "refused")

    # C09 flip "known status" -> unknown status
    def testC09FlipKnownStatus(self):
        self.assertEqual(self.run9(accountStatus="vip")["result"], "invalid")

    # C10 flip "answers are booleans" -> licence answer as text
    def testC10FlipBooleans(self):
        self.assertEqual(self.run9(hasPhysicalLicence="yes")["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
