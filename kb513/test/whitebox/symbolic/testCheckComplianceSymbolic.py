# VF8 Check MOT and insurance - symbolic execution testing
# Symbolic inputs: A vehicle age, M MOT expiry, I insurance expiry, T today.
# N means the MOT is needed (A >= 3). m = days from T to M and i = days from T to I.
# P1 to P3 stop early with "invalid". After that the MOT part has 4 outcomes
# (skipped, expired, soon, fine) and the insurance part has 3 (expired, soon, fine),
# which gives 12 paths P4 to P15.

import unittest
from datetime import date, timedelta

from fleet.check_compliance import check_compliance

TODAY = date(2026, 12, 26)


def day(n):
    return TODAY + timedelta(days=n)


# MOT outcomes: (age, MOT expiry)
MOT = {"skip": (2, None),      # A < 3
       "expired": (5, day(-5)),    # N and m < 0
       "soon": (5, day(10)),       # N and 0 <= m <= 30
       "fine": (5, day(90))}       # N and m > 30

# insurance outcomes
INSURANCE = {"expired": day(-5), "soon": day(10), "fine": day(90)}


class checkComplianceSymbolicTests(unittest.TestCase):

    # P1: T is not a date OR I is not a date
    def testP1BadDates(self):
        self.assertEqual(check_compliance(5, day(5), day(5), None)["result"], "invalid")
        self.assertEqual(check_compliance(5, day(5), "x", TODAY)["result"], "invalid")

    # P2: dates ok AND (A is not a number OR A < 0)
    def testP2BadAge(self):
        self.assertEqual(check_compliance("5", day(5), day(5), TODAY)["result"], "invalid")
        self.assertEqual(check_compliance(-1, day(5), day(5), TODAY)["result"], "invalid")

    # P3: A ok AND A >= 3 AND M is not a date
    def testP3BadMot(self):
        self.assertEqual(check_compliance(5, None, day(5), TODAY)["result"], "invalid")

    # P4 to P15: every pairing of an MOT outcome and an insurance outcome
    def testP4toP15(self):
        number = 4
        for mot in ["skip", "expired", "soon", "fine"]:
            for insurance in ["expired", "soon", "fine"]:
                if "expired" in (mot, insurance):
                    want = "blocked"
                elif "soon" in (mot, insurance):
                    want = "warning"
                else:
                    want = "ok"
                age, motDate = MOT[mot]
                with self.subTest(path="P" + str(number), mot=mot, insurance=insurance):
                    result = check_compliance(age, motDate, INSURANCE[insurance], TODAY)
                    self.assertEqual(result["result"], want)
                    if want == "ok":
                        # P6 skips the MOT, so its reason must say so; P15 checks both
                        if mot == "skip":
                            self.assertEqual(result["reason"],
                                             "Insurance is in date. MOT check skipped because the vehicle is under 3 years old.")
                        else:
                            self.assertEqual(result["reason"], "MOT and insurance are in date.")
                number += 1


if __name__ == "__main__":
    unittest.main()
