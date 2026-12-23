import random
import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from pricing import createInvoice


class invoiceRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
        self.tempDir = TemporaryDirectory()
        self.addCleanup(self.tempDir.cleanup)
        self.startTime = datetime(2026, 12, 23, 9, 0)
        self.endTime = self.startTime + timedelta(hours=10)
        self.booking = {
            "bookingId": "BK001",
            "memberId": "M001",
            "carCategory": "economy",
            "startTime": self.startTime,
            "endTime": self.endTime,
            "bookingDate": date(2026, 12, 20),
            "membershipLevel": "silver",
            "promoCode": "SAVE10",
            "bookingStatus": "completed",
            "startMileage": 1000,
            "endMileage": 1050,
            "returnTime": self.endTime + timedelta(minutes=16),
            "cancelTime": None,
            "invoiceDir": self.tempDir.name
        }
        self.quotes = [
            ("economy", "basic", None, 3200, 20, 600),
            ("economy", "silver", None, 3040, 20, 600),
            ("economy", "silver", "SAVE10", 2736, 20, 600),
            ("economy", "gold", "SAVE5", 2380, 20, 600),
            ("standard", "silver", "SAVE10", 4104, 25, 900),
            ("premium", "gold", "SAVE10", 6480, 35, 1500),
            ("premium", "basic", "SAVE5", 7500, 35, 1500)
        ]

    def makeInvoice(self, **changes):
        booking = self.booking.copy()
        booking.update(changes)
        return createInvoice(**booking)

    def testRandomCompletedInvoices(self):
        lateCases = [
            (-10800, 900, 0),
            (901, 4500, 1),
            (4501, 8100, 2),
            (8101, 11700, 3),
            (83701, 87300, 24)
        ]
        seenIds = set()

        for sample in range(60):
            category, level, code, finalPence, milePence, latePence = (
                self.rng.choice(self.quotes)
            )
            minSecs, maxSecs, lateHrs = self.rng.choice(lateCases)
            lateSecs = self.rng.randint(minSecs, maxSecs)
            startTime = self.startTime + timedelta(
                days=self.rng.randint(0, 5),
                minutes=self.rng.randint(0, 59)
            )
            endTime = startTime + timedelta(hours=self.rng.randint(8, 24))
            startMileage = self.rng.randint(0, 99999)
            drivenTenths = self.rng.randint(0, 2000)
            endMileage = Decimal(startMileage) + Decimal(drivenTenths) / 10
            chargedTenths = max(drivenTenths - 200, 0)
            mileagePence = (chargedTenths * milePence + 5) // 10
            feePence = lateHrs * latePence
            totalPence = finalPence + mileagePence + feePence
            bookingId = "BK" + str(self.rng.randint(1000, 999999))
            memberId = "M" + str(self.rng.randint(1000, 999999))

            with self.subTest(
                category=category, level=level, code=code,
                lateSecs=lateSecs, drivenTenths=drivenTenths, sample=sample
            ):
                invoice = self.makeInvoice(
                    bookingId=" " + bookingId + " ",
                    memberId=" " + memberId + " ",
                    carCategory=" " + category.upper() + " ",
                    membershipLevel=level,
                    promoCode=code,
                    startTime=startTime,
                    endTime=endTime,
                    startMileage=startMileage,
                    endMileage=endMileage,
                    returnTime=endTime + timedelta(seconds=lateSecs)
                )
                self.assertEqual(invoice["bookingId"], bookingId)
                self.assertEqual(invoice["memberId"], memberId)
                self.assertEqual(invoice["carCategory"], category)
                self.assertEqual(
                    invoice["finalTimeCharge"], Decimal(finalPence) / 100
                )
                self.assertEqual(
                    invoice["mileageCharge"], Decimal(mileagePence) / 100
                )
                self.assertEqual(invoice["lateFee"], Decimal(feePence) / 100)
                self.assertEqual(invoice["total"], Decimal(totalPence) / 100)
                self.assertNotIn(invoice["invoiceId"], seenIds)
                seenIds.add(invoice["invoiceId"])
                self.assertEqual(
                    Path(invoice["invoicePath"]).read_text(encoding="utf-8"),
                    invoice["invoiceText"]
                )

    def testRandomCancelledInvoices(self):
        cases = [
            (86400, 259200, 0),
            (7200, 86399, 25),
            (1, 7199, 50),
            (-86400, 0, 100)
        ]

        for minSecs, maxSecs, expectedPct in cases:
            for sample in range(15):
                category, level, code, finalPence, milePence, latePence = (
                    self.rng.choice(self.quotes)
                )
                noticeSecs = self.rng.randint(minSecs, maxSecs)
                feePence = (finalPence * expectedPct + 50) // 100

                with self.subTest(
                    category=category, level=level, code=code,
                    noticeSecs=noticeSecs, sample=sample
                ):
                    invoice = self.makeInvoice(
                        carCategory=category,
                        membershipLevel=level,
                        promoCode=code,
                        bookingStatus="cancelled",
                        returnTime=None,
                        cancelTime=self.startTime - timedelta(seconds=noticeSecs)
                    )
                    self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
                    self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
                    self.assertEqual(invoice["lateFee"], Decimal("0.00"))
                    self.assertEqual(
                        invoice["cancelFee"], Decimal(feePence) / 100
                    )
                    self.assertEqual(invoice["total"], Decimal(feePence) / 100)

    def testRandomNoShows(self):
        for sample in range(20):
            category, level, code, finalPence, milePence, latePence = (
                self.rng.choice(self.quotes)
            )
            delaySecs = self.rng.randint(0, 86400)

            with self.subTest(
                category=category, delaySecs=delaySecs, sample=sample
            ):
                invoice = self.makeInvoice(
                    carCategory=category,
                    membershipLevel=level,
                    promoCode=code,
                    bookingStatus="noshow",
                    returnTime=None,
                    cancelTime=self.startTime + timedelta(seconds=delaySecs)
                )
                self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
                self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
                self.assertEqual(invoice["lateFee"], Decimal("0.00"))
                self.assertEqual(invoice["cancelFee"], Decimal(finalPence) / 100)
                self.assertEqual(invoice["total"], Decimal(finalPence) / 100)

    def testRandomAwareInvoices(self):
        startUtc = self.startTime.replace(tzinfo=timezone.utc)
        endUtc = self.endTime.replace(tzinfo=timezone.utc)

        for sample in range(20):
            startZone = timezone(timedelta(hours=self.rng.randint(-12, 14)))
            endZone = timezone(timedelta(hours=self.rng.randint(-12, 14)))
            returnZone = timezone(timedelta(hours=self.rng.randint(-12, 14)))
            lateSecs = self.rng.randint(901, 4499)

            with self.subTest(lateSecs=lateSecs, sample=sample):
                invoice = self.makeInvoice(
                    startTime=startUtc.astimezone(startZone),
                    endTime=endUtc.astimezone(endZone),
                    returnTime=(
                        endUtc + timedelta(seconds=lateSecs)
                    ).astimezone(returnZone)
                )
                self.assertEqual(invoice["lateFee"], Decimal("6.00"))
                self.assertEqual(invoice["total"], Decimal("39.36"))

    def testRandomInvalidInputs(self):
        cases = [
            (
                "bookingId", [None, 123, True, "", "   "],
                "Booking ID must be non-empty text."
            ),
            (
                "bookingId", ["BK\n001", "BK\r001"],
                "Booking ID must be on one line."
            ),
            (
                "memberId", [None, 123, True, "", "   "],
                "Member ID must be non-empty text."
            ),
            (
                "memberId", ["M\n001", "M\r001"],
                "Member ID must be on one line."
            ),
            (
                "bookingStatus", [None, 123, True],
                "Booking status must be text."
            ),
            (
                "bookingStatus", ["", "pending", "active"],
                "Unknown booking status."
            ),
            (
                "bookingDate", [None, True, "2026-12-20", datetime(2026, 12, 20)],
                "Booking date must be a date without a time."
            ),
            (
                "invoiceDir", [None, 123, True, [], {}],
                "Invoice directory must be text or a Path."
            ),
            (
                "invoiceDir", ["", "   "],
                "Invoice directory cannot be blank."
            ),
            (
                "carCategory", ["unknown", "van", "luxury"],
                "Unknown vehicle category."
            ),
            (
                "membershipLevel", ["platinum", "unknown", ""],
                "Unknown membership level."
            ),
            (
                "promoCode", ["UNKNOWN", "SAVE20"],
                "Unknown promo code."
            )
        ]

        for field, invalidValues, message in cases:
            for sample in range(10):
                value = self.rng.choice(invalidValues)

                with self.subTest(field=field, value=value, sample=sample):
                    with self.assertRaisesRegex(ValueError, message):
                        self.makeInvoice(**{field: value})

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testRandomInconsistentStatuses(self):
        cases = [
            ("completed", "Completed bookings cannot have a cancellation time."),
            ("cancelled", "Cancelled and no-show bookings cannot have a return time."),
            ("noshow", "Cancelled and no-show bookings cannot have a return time.")
        ]

        for status, message in cases:
            for sample in range(10):
                cancelTime = self.startTime + timedelta(
                    seconds=self.rng.randint(-86400, 86400)
                )

                with self.subTest(status=status, sample=sample):
                    with self.assertRaisesRegex(ValueError, message):
                        self.makeInvoice(
                            bookingStatus=status, cancelTime=cancelTime
                        )

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testRandomReturnsBeforeStart(self):
        for aware in [False, True]:
            for sample in range(10):
                startTime = self.startTime
                endTime = self.endTime
                earlySecs = self.rng.randint(1, 86400)

                if aware:
                    timeZone = timezone(
                        timedelta(hours=self.rng.randint(-12, 14))
                    )
                    startTime = startTime.replace(tzinfo=timeZone)
                    endTime = endTime.replace(tzinfo=timeZone)

                returnTime = startTime - timedelta(seconds=earlySecs)

                if aware:
                    returnTime = returnTime.astimezone(timezone.utc)

                with self.subTest(
                    aware=aware, earlySecs=earlySecs, sample=sample
                ):
                    with self.assertRaisesRegex(
                        ValueError, "Return time cannot be before booking start."
                    ):
                        self.makeInvoice(
                            startTime=startTime,
                            endTime=endTime,
                            returnTime=returnTime
                        )

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testRandomNestedDirectories(self):
        for sample in range(10):
            invoiceDir = (
                Path(self.tempDir.name)
                / ("batch" + str(self.rng.randint(1000, 9999)))
                / "invoices"
            )

            with self.subTest(invoiceDir=invoiceDir, sample=sample):
                invoice = self.makeInvoice(invoiceDir=invoiceDir)
                invoicePath = Path(invoice["invoicePath"])
                self.assertTrue(invoicePath.is_file())
                self.assertEqual(invoicePath.parent, invoiceDir.resolve())

    def testRandomInvoiceCollisions(self):
        for sample in range(10):
            fixedId = UUID(int=self.rng.getrandbits(128), version=4)

            with self.subTest(sample=sample):
                with patch("pricing.uuid4", return_value=fixedId):
                    invoice = self.makeInvoice()
                    invoicePath = Path(invoice["invoicePath"])
                    originalText = invoicePath.read_text(encoding="utf-8")

                    with self.assertRaises(FileExistsError):
                        self.makeInvoice(
                            endMileage=self.rng.randint(1100, 2000)
                        )

                self.assertEqual(
                    invoicePath.read_text(encoding="utf-8"), originalText
                )