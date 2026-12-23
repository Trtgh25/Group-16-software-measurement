import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from pricing import createInvoice


class invoiceSpecTests(unittest.TestCase):

    def setUp(self):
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

    def makeInvoice(self, **changes):
        booking = self.booking.copy()
        booking.update(changes)
        return createInvoice(**booking)

    def testCompletedBreakdown(self):
        invoice = self.makeInvoice()
        expected = {
            "originalTimeCharge": "32.00",
            "membershipDiscount": "1.60",
            "promoDiscount": "3.04",
            "finalTimeCharge": "27.36",
            "billedTimeCharge": "27.36",
            "mileageCharge": "6.00",
            "lateFee": "6.00",
            "cancelFee": "0.00",
            "total": "39.36"
        }

        for field, amount in expected.items():
            with self.subTest(field=field):
                self.assertIsInstance(invoice[field], Decimal)
                self.assertEqual(invoice[field], Decimal(amount))
                self.assertEqual(str(invoice[field]), amount)

        self.assertEqual(invoice["currency"], "GBP")

    def testVehicleCategories(self):
        cases = [
            ("economy", "32.00", "6.00", "6.00", "39.36"),
            ("standard", "48.00", "7.50", "9.00", "57.54"),
            ("premium", "80.00", "10.50", "15.00", "93.90")
        ]

        for category, timeCharge, mileageCharge, lateFee, total in cases:
            with self.subTest(category=category):
                invoice = self.makeInvoice(carCategory=category)
                self.assertEqual(invoice["originalTimeCharge"], Decimal(timeCharge))
                self.assertEqual(invoice["mileageCharge"], Decimal(mileageCharge))
                self.assertEqual(invoice["lateFee"], Decimal(lateFee))
                self.assertEqual(invoice["total"], Decimal(total))

    def testDiscountCombinations(self):
        cases = [
            ("basic", None, "0.00", "0.00", "44.00"),
            ("silver", None, "1.60", "0.00", "42.40"),
            ("silver", "SAVE10", "1.60", "3.04", "39.36"),
            ("silver", "SAVE5", "1.60", "5.00", "37.40"),
            ("gold", "SAVE10", "3.20", "2.88", "37.92")
        ]

        for level, code, membershipDiscount, promoDiscount, total in cases:
            with self.subTest(level=level, code=code):
                invoice = self.makeInvoice(
                    membershipLevel=level, promoCode=code
                )
                self.assertEqual(
                    invoice["membershipDiscount"], Decimal(membershipDiscount)
                )
                self.assertEqual(invoice["promoDiscount"], Decimal(promoDiscount))
                self.assertEqual(invoice["total"], Decimal(total))

    def testReturnBoundaries(self):
        cases = [
            (-60, "0.00", "33.36"),
            (0, "0.00", "33.36"),
            (15, "0.00", "33.36"),
            (16, "6.00", "39.36"),
            (75, "6.00", "39.36"),
            (76, "12.00", "45.36")
        ]

        for mins, expectedFee, expectedTotal in cases:
            with self.subTest(mins=mins):
                invoice = self.makeInvoice(
                    returnTime=self.endTime + timedelta(minutes=mins)
                )
                self.assertEqual(invoice["lateFee"], Decimal(expectedFee))
                self.assertEqual(invoice["total"], Decimal(expectedTotal))

    def testCancellationBands(self):
        cases = [
            (48, "0.00"),
            (24, "0.00"),
            (12, "6.84"),
            (2, "6.84"),
            (1, "13.68"),
            (0, "27.36"),
            (-1, "27.36")
        ]

        for noticeHrs, expectedFee in cases:
            with self.subTest(noticeHrs=noticeHrs):
                invoice = self.makeInvoice(
                    bookingStatus="cancelled",
                    returnTime=None,
                    cancelTime=self.startTime - timedelta(hours=noticeHrs)
                )
                self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
                self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
                self.assertEqual(invoice["lateFee"], Decimal("0.00"))
                self.assertEqual(invoice["cancelFee"], Decimal(expectedFee))
                self.assertEqual(invoice["total"], Decimal(expectedFee))

    def testNoShowFees(self):
        for mins in [0, 1, 60]:
            with self.subTest(mins=mins):
                invoice = self.makeInvoice(
                    bookingStatus="noshow",
                    returnTime=None,
                    cancelTime=self.startTime + timedelta(minutes=mins)
                )
                self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
                self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
                self.assertEqual(invoice["lateFee"], Decimal("0.00"))
                self.assertEqual(invoice["cancelFee"], Decimal("27.36"))
                self.assertEqual(invoice["total"], Decimal("27.36"))
                self.assertIn("Status: No-show", invoice["invoiceText"])

    def testNoShowBeforeStart(self):
        with self.assertRaisesRegex(
            ValueError, "A no-show cannot be recorded before the start time."
        ):
            self.makeInvoice(
                bookingStatus="noshow",
                returnTime=None,
                cancelTime=self.startTime - timedelta(seconds=1)
            )

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testAwareTimes(self):
        plusTwo = timezone(timedelta(hours=2))
        startTime = self.startTime.replace(tzinfo=plusTwo)
        endTime = self.endTime.replace(tzinfo=plusTwo)
        invoice = self.makeInvoice(
            startTime=startTime,
            endTime=endTime,
            returnTime=datetime(2026, 12, 23, 17, 16, tzinfo=timezone.utc)
        )

        self.assertEqual(invoice["lateFee"], Decimal("6.00"))
        self.assertEqual(invoice["total"], Decimal("39.36"))

        with self.assertRaisesRegex(
            ValueError, "Return time cannot be before booking start."
        ):
            self.makeInvoice(
                startTime=startTime,
                endTime=endTime,
                returnTime=datetime(2026, 12, 23, 6, 59, tzinfo=timezone.utc)
            )

    def testInvoiceFile(self):
        invoice = self.makeInvoice()
        invoicePath = Path(invoice["invoicePath"])
        text = invoicePath.read_text(encoding="utf-8")

        self.assertTrue(invoicePath.is_file())
        self.assertEqual(invoicePath.parent, Path(self.tempDir.name).resolve())
        self.assertEqual(invoicePath.name, invoice["invoiceId"] + ".txt")
        self.assertEqual(text, invoice["invoiceText"])
        self.assertTrue(text.startswith("CAR SHARING INVOICE\n"))
        self.assertIn("Booking ID: BK001", text)
        self.assertIn("Member ID: M001", text)
        self.assertIn("Total due: GBP 39.36", text)
        self.assertEqual(invoice["issuedDate"], date.today().isoformat())
        self.assertTrue(invoice["invoiceId"].startswith("INV-"))
        self.assertEqual(UUID(invoice["invoiceId"][4:]).version, 4)

    def testUniqueInvoices(self):
        first = self.makeInvoice()
        second = self.makeInvoice()

        self.assertNotEqual(first["invoiceId"], second["invoiceId"])
        self.assertNotEqual(first["invoicePath"], second["invoicePath"])
        self.assertTrue(Path(first["invoicePath"]).is_file())
        self.assertTrue(Path(second["invoicePath"]).is_file())

    def testExistingInvoiceNotOverwritten(self):
        fixedId = UUID("00000000-0000-4000-8000-000000000001")

        with patch("pricing.uuid4", return_value=fixedId):
            invoice = self.makeInvoice()
            invoicePath = Path(invoice["invoicePath"])
            originalText = invoicePath.read_text(encoding="utf-8")

            with self.assertRaises(FileExistsError):
                self.makeInvoice(endMileage=1100)

        self.assertEqual(invoicePath.read_text(encoding="utf-8"), originalText)

    def testNestedDirectory(self):
        invoiceDir = Path(self.tempDir.name) / "nested" / "invoices"
        invoice = self.makeInvoice(invoiceDir=invoiceDir)
        invoicePath = Path(invoice["invoicePath"])

        self.assertTrue(invoicePath.is_file())
        self.assertEqual(invoicePath.parent, invoiceDir.resolve())

    def testNormalisedDetails(self):
        invoice = self.makeInvoice(
            bookingId=" BK001 ",
            memberId=" M001 ",
            carCategory=" ECONOMY ",
            membershipLevel=" Silver ",
            promoCode=" save10 ",
            bookingStatus=" COMPLETED "
        )

        self.assertEqual(invoice["bookingId"], "BK001")
        self.assertEqual(invoice["memberId"], "M001")
        self.assertEqual(invoice["carCategory"], "economy")
        self.assertEqual(invoice["membershipLevel"], "silver")
        self.assertEqual(invoice["promoCode"], "SAVE10")
        self.assertEqual(invoice["bookingStatus"], "completed")
        self.assertEqual(invoice["total"], Decimal("39.36"))

    def testInvalidIdentityDetails(self):
        fields = [
            ("bookingId", "Booking ID"),
            ("memberId", "Member ID")
        ]
        cases = [
            (None, "must be non-empty text."),
            (123, "must be non-empty text."),
            (True, "must be non-empty text."),
            ("", "must be non-empty text."),
            ("   ", "must be non-empty text."),
            ("one\ntwo", "must be on one line."),
            ("one\rtwo", "must be on one line.")
        ]

        for field, label in fields:
            for value, message in cases:
                with self.subTest(field=field, value=value):
                    with self.assertRaisesRegex(ValueError, label + " " + message):
                        self.makeInvoice(**{field: value})

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testInvalidStatuses(self):
        cases = [
            (None, "Booking status must be text."),
            (123, "Booking status must be text."),
            (True, "Booking status must be text."),
            ("", "Unknown booking status."),
            ("   ", "Unknown booking status."),
            ("pending", "Unknown booking status.")
        ]

        for status, message in cases:
            with self.subTest(status=status):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeInvoice(bookingStatus=status)

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testInvalidBookingDates(self):
        cases = [
            None, 123, True, "2026-12-20",
            datetime(2026, 12, 20)
        ]

        for bookingDate in cases:
            with self.subTest(bookingDate=bookingDate):
                with self.assertRaisesRegex(
                    ValueError, "Booking date must be a date without a time."
                ):
                    self.makeInvoice(bookingDate=bookingDate)

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testInvalidDirectories(self):
        cases = [
            (None, "Invoice directory must be text or a Path."),
            (123, "Invoice directory must be text or a Path."),
            (True, "Invoice directory must be text or a Path."),
            ("", "Invoice directory cannot be blank."),
            ("   ", "Invoice directory cannot be blank.")
        ]

        for invoiceDir, message in cases:
            with self.subTest(invoiceDir=invoiceDir):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeInvoice(invoiceDir=invoiceDir)

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testInconsistentStatusData(self):
        cases = [
            ("completed", "Completed bookings cannot have a cancellation time."),
            ("cancelled", "Cancelled and no-show bookings cannot have a return time."),
            ("noshow", "Cancelled and no-show bookings cannot have a return time.")
        ]

        for status, message in cases:
            with self.subTest(status=status):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeInvoice(
                        bookingStatus=status, cancelTime=self.startTime
                    )

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testMissingEventAndMileage(self):
        cases = [
            ({"startMileage": None}, "Start mileage must be a number."),
            ({"endMileage": None}, "End mileage must be a number."),
            ({"returnTime": None}, "Return time must be a datetime."),
            (
                {"bookingStatus": "cancelled", "returnTime": None},
                "Cancellation time must be a datetime."
            ),
            (
                {"bookingStatus": "noshow", "returnTime": None},
                "Cancellation time must be a datetime."
            )
        ]

        for changes, message in cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeInvoice(**changes)

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])

    def testInvalidPricingData(self):
        cases = [
            ({"carCategory": "van"}, "Unknown vehicle category."),
            ({"membershipLevel": "platinum"}, "Unknown membership level."),
            ({"promoCode": "UNKNOWN"}, "Unknown promo code."),
            (
                {"endTime": self.startTime + timedelta(minutes=30)},
                "Minimum booking duration is one hour."
            ),
            (
                {"returnTime": self.startTime - timedelta(seconds=1)},
                "Return time cannot be before booking start."
            ),
            (
                {"bookingDate": date(2027, 2, 1)},
                "Promo code has expired."
            )
        ]

        for changes, message in cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeInvoice(**changes)

        self.assertEqual(list(Path(self.tempDir.name).rglob("*.txt")), [])