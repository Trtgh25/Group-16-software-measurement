# MD3 Years licence held - random-based testing
# Random ages, issue dates and categories with a fixed seed so runs repeat

import random
import unittest
from datetime import date, datetime, timedelta

from drivers.yearsHeld import checkYearsHeld

TODAY = date(2026, 12, 16)


def fullYears(issue):
    return TODAY.year - issue.year - (
        (TODAY.month, TODAY.day) < (issue.month, issue.day)
    )


class yearsHeldRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(682)

    def expected(self, age, issue, category):
        years = fullYears(issue)
        if years > age - 17:
            return "rejected"
        if years < (2 if age < 25 else 1):
            return "rejected"
        if years < 2:
            return "normalCarsOnly"
        return "allCars"

    def testRandomValidDrivers(self):
        for sample in range(100):
            age = self.rng.randint(21, 90)
            issue = TODAY - timedelta(days=self.rng.randint(0, 365 * (age - 17)))
            category = self.rng.choice(["normal", "special"])

            with self.subTest(age=age, issue=issue, category=category):
                self.assertEqual(
                    checkYearsHeld(age, issue, category, TODAY, None)["result"],
                    self.expected(age, issue, category),
                )

    def testRandomFutureIssueDates(self):
        for sample in range(30):
            issue = TODAY + timedelta(days=self.rng.randint(1, 3000))

            with self.subTest(issue=issue):
                self.assertEqual(
                    checkYearsHeld(30, issue, "normal", TODAY, None)["result"],
                    "rejected",
                )

    def testRandomMissingIssueDates(self):
        for sample in range(30):
            code = self.rng.choice([
                None, "", "   ", self.rng.randint(1000, 9999),
                "DVLA" + str(self.rng.randint(1000, 9999)),
            ])
            expected = "pending" if isinstance(code, str) and code.strip() else "rejected"

            with self.subTest(code=code):
                self.assertEqual(
                    checkYearsHeld(30, None, "normal", TODAY, code)["result"],
                    expected,
                )

    def testRandomIssuedBeforeSeventeen(self):
        for sample in range(30):
            age = self.rng.randint(21, 90)
            years = self.rng.randint(age - 16, age + 10)
            issue = date(TODAY.year - years, 1, 1)

            with self.subTest(age=age, issue=issue):
                self.assertEqual(
                    checkYearsHeld(age, issue, "normal", TODAY, None)["result"],
                    "rejected",
                )

    def testRandomInvalidInputs(self):
        for sample in range(30):
            age, today, category, issue = 30, TODAY, "normal", date(2020, 1, 1)
            choice = self.rng.randint(0, 3)

            if choice == 0:
                age = self.rng.choice([
                    str(self.rng.randint(21, 90)), True, 30.5,
                    self.rng.randint(101, 500), -self.rng.randint(1, 50),
                ])
            elif choice == 1:
                today = self.rng.choice([None, "2026-12-16", datetime(2026, 12, 16, 12, 0)])
            elif choice == 2:
                category = self.rng.choice(["van", "", "luxury"])
            else:
                issue = self.rng.choice(["2020-01-01", 2020, datetime(2020, 1, 1, 8, 0)])

            with self.subTest(choice=choice, sample=sample):
                self.assertEqual(
                    checkYearsHeld(age, issue, category, today, None)["result"],
                    "invalid",
                )


if __name__ == "__main__":
    unittest.main()
