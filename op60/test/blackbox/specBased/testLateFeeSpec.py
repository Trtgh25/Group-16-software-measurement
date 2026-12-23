import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from pricing import calcLateFee


class lateFeeSpecTests(unittest.TestCase):

    def setUp(self):
        self.dueTime = datetime(2026, 12, 23, 9, 0)
        self.returnTime = self.dueTime + timedelta(minutes=16)

    def testVehicleRates(self):
        cases = [
            ("economy", "6.00"),
            ("standard", "9.00"),
            ("premium", "15.00")
        ]

        for category, expected in cases:
            with self.subTest(category=category):
                result = calcLateFee(
                    category, self.dueTime, self.returnTime
                )
                self.assertEqual(result["hourlyRate"], Decimal(expected))
                self.assertEqual(result["feeAmt"], Decimal(expected))
                self.assertEqual(result["chargedHrs"], 1)

    def testCategoryFormatting(self):
        cases = [
            (" ECONOMY ", "economy", "6.00"),
            ("Standard", "standard", "9.00"),
            (" PREMIUM ", "premium", "15.00")
        ]

        for category, expectedCategory, expectedFee in cases:
            with self.subTest(category=category):
                result = calcLateFee(
                    category, self.dueTime, self.returnTime
                )
                self.assertEqual(result["carCategory"], expectedCategory)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testEarlyReturns(self):
        for delay in [timedelta(days=-1), timedelta(seconds=-1)]:
            with self.subTest(delay=delay):
                result = calcLateFee(
                    "economy", self.dueTime, self.dueTime + delay
                )
                self.assertEqual(result["lateMins"], 0)
                self.assertEqual(result["chargedHrs"], 0)
                self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testGracePeriod(self):
        cases = [
            (0, 0),
            (1, 1 / 60),
            (899, 899 / 60),
            (900, 15)
        ]

        for seconds, expectedMins in cases:
            with self.subTest(seconds=seconds):
                result = calcLateFee(
                    "economy",
                    self.dueTime,
                    self.dueTime + timedelta(seconds=seconds)
                )
                self.assertEqual(result["lateMins"], expectedMins)
                self.assertEqual(result["chargedHrs"], 0)
                self.assertEqual(result["feeAmt"], Decimal("0.00"))

    def testHourBoundaries(self):
        cases = [
            (900, 0, "0.00"),
            (901, 1, "6.00"),
            (4499, 1, "6.00"),
            (4500, 1, "6.00"),
            (4501, 2, "12.00"),
            (8099, 2, "12.00"),
            (8100, 2, "12.00"),
            (8101, 3, "18.00")
        ]

        for seconds, expectedHrs, expectedFee in cases:
            with self.subTest(seconds=seconds):
                result = calcLateFee(
                    "economy",
                    self.dueTime,
                    self.dueTime + timedelta(seconds=seconds)
                )
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testFractionalSeconds(self):
        cases = [
            (900, 1, "6.00"),
            (4500, 2, "12.00"),
            (8100, 3, "18.00")
        ]

        for seconds, expectedHrs, expectedFee in cases:
            with self.subTest(seconds=seconds):
                result = calcLateFee(
                    "economy",
                    self.dueTime,
                    self.dueTime + timedelta(
                        seconds=seconds, microseconds=1
                    )
                )
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testLongReturnsNoCap(self):
        cases = [
            ("economy", 1440, 24, "144.00"),
            ("economy", 1455, 24, "144.00"),
            ("economy", 1456, 25, "150.00"),
            ("economy", 2880, 48, "288.00"),
            ("standard", 1440, 24, "216.00"),
            ("premium", 1440, 24, "360.00")
        ]

        for category, mins, expectedHrs, expectedFee in cases:
            with self.subTest(category=category, mins=mins):
                result = calcLateFee(
                    category,
                    self.dueTime,
                    self.dueTime + timedelta(minutes=mins)
                )
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))

    def testResultBreakdown(self):
        result = calcLateFee(
            "standard",
            self.dueTime,
            self.dueTime + timedelta(minutes=76)
        )

        self.assertEqual(result["carCategory"], "standard")
        self.assertEqual(result["lateMins"], 76)
        self.assertEqual(result["graceMins"], 15)
        self.assertEqual(result["chargedHrs"], 2)
        self.assertEqual(result["hourlyRate"], Decimal("9.00"))
        self.assertEqual(result["feeAmt"], Decimal("18.00"))
        self.assertIsInstance(result["chargedHrs"], int)
        self.assertIsInstance(result["hourlyRate"], Decimal)
        self.assertIsInstance(result["feeAmt"], Decimal)
        self.assertEqual(str(result["hourlyRate"]), "9.00")
        self.assertEqual(str(result["feeAmt"]), "18.00")

    def testInvalidCategoryTypes(self):
        for category in [None, 123, True, False, [], {}]:
            with self.subTest(category=category):
                with self.assertRaisesRegex(
                    ValueError, "Vehicle category must be text."
                ):
                    calcLateFee(
                        category, self.dueTime, self.returnTime
                    )

    def testUnknownCategories(self):
        for category in ["", "   ", "luxury", "van"]:
            with self.subTest(category=category):
                with self.assertRaisesRegex(
                    ValueError, "Unknown vehicle category."
                ):
                    calcLateFee(
                        category, self.dueTime, self.returnTime
                    )

    def testInvalidDueTimes(self):
        cases = [
            None, "2026-12-23", 123, True, [],
            date(2026, 12, 23)
        ]

        for dueTime in cases:
            with self.subTest(dueTime=dueTime):
                with self.assertRaisesRegex(
                    ValueError, "Due time must be a datetime."
                ):
                    calcLateFee(
                        "economy", dueTime, self.returnTime
                    )

    def testInvalidReturnTimes(self):
        cases = [
            None, "2026-12-23", 123, True, [],
            date(2026, 12, 23)
        ]

        for returnTime in cases:
            with self.subTest(returnTime=returnTime):
                with self.assertRaisesRegex(
                    ValueError, "Return time must be a datetime."
                ):
                    calcLateFee(
                        "economy", self.dueTime, returnTime
                    )

    def testMixedTimeZones(self):
        cases = [
            (
                self.dueTime,
                self.returnTime.replace(tzinfo=timezone.utc)
            ),
            (
                self.dueTime.replace(tzinfo=timezone.utc),
                self.returnTime
            )
        ]

        for dueTime, returnTime in cases:
            with self.subTest(dueTime=dueTime, returnTime=returnTime):
                with self.assertRaisesRegex(
                    ValueError,
                    "Due and return times must use compatible time zones."
                ):
                    calcLateFee("economy", dueTime, returnTime)

    def testCompatibleTimeZones(self):
        plusTwo = timezone(timedelta(hours=2))

        cases = [
            (
                self.dueTime.replace(tzinfo=timezone.utc),
                self.returnTime.replace(tzinfo=timezone.utc),
                16, 1, "6.00"
            ),
            (
                self.dueTime.replace(tzinfo=plusTwo),
                datetime(2026, 12, 23, 7, 16, tzinfo=timezone.utc),
                16, 1, "6.00"
            ),
            (
                self.dueTime.replace(tzinfo=plusTwo),
                datetime(2026, 12, 23, 7, 0, tzinfo=timezone.utc),
                0, 0, "0.00"
            ),
            (
                self.dueTime.replace(tzinfo=plusTwo),
                datetime(2026, 12, 23, 6, 59, tzinfo=timezone.utc),
                0, 0, "0.00"
            )
        ]

        for dueTime, returnTime, expectedMins, expectedHrs, expectedFee in cases:
            with self.subTest(dueTime=dueTime, returnTime=returnTime):
                result = calcLateFee("economy", dueTime, returnTime)
                self.assertEqual(result["lateMins"], expectedMins)
                self.assertEqual(result["chargedHrs"], expectedHrs)
                self.assertEqual(result["feeAmt"], Decimal(expectedFee))