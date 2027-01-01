import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice


class invoiceSymbolicTests(unittest.TestCase):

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

    def testS01BookingIdType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking ID must be non-empty text."
        ):
            self.makeInvoice(bookingId=None)

    def testS02BookingIdBlank(self):
        with self.assertRaisesRegex(
            ValueError, "Booking ID must be non-empty text."
        ):
            self.makeInvoice(bookingId="   ")

    def testS03BookingIdLineBreak(self):
        for bookingId in ["BK\n001", "BK\r001"]:
            with self.subTest(bookingId=bookingId):
                with self.assertRaisesRegex(
                    ValueError, "Booking ID must be on one line."
                ):
                    self.makeInvoice(bookingId=bookingId)

    def testS04MemberIdType(self):
        with self.assertRaisesRegex(
            ValueError, "Member ID must be non-empty text."
        ):
            self.makeInvoice(memberId=None)

    def testS05MemberIdBlank(self):
        with self.assertRaisesRegex(
            ValueError, "Member ID must be non-empty text."
        ):
            self.makeInvoice(memberId="   ")

    def testS06MemberIdLineBreak(self):
        for memberId in ["M\n001", "M\r001"]:
            with self.subTest(memberId=memberId):
                with self.assertRaisesRegex(
                    ValueError, "Member ID must be on one line."
                ):
                    self.makeInvoice(memberId=memberId)

    def testS07StatusType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking status must be text."
        ):
            self.makeInvoice(bookingStatus=None)

    def testS08UnknownStatus(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown booking status."
        ):
            self.makeInvoice(bookingStatus="active")

    def testS09BookingDateType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            self.makeInvoice(bookingDate=None)

    def testS10BookingDateWithTime(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            self.makeInvoice(bookingDate=datetime(2026, 12, 20))

    def testS11DirectoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Invoice directory must be text or a Path."
        ):
            self.makeInvoice(invoiceDir=None)

    def testS12BlankDirectory(self):
        with self.assertRaisesRegex(
            ValueError, "Invoice directory cannot be blank."
        ):
            self.makeInvoice(invoiceDir="   ")

    def testS13CompletedWithCancellationTime(self):
        with self.assertRaisesRegex(
            ValueError, "Completed bookings cannot have a cancellation time."
        ):
            self.makeInvoice(cancelTime=self.startTime)

    def testS14ReturnBeforeStart(self):
        with self.assertRaisesRegex(
            ValueError, "Return time cannot be before booking start."
        ):
            self.makeInvoice(
                returnTime=self.startTime - timedelta(seconds=1)
            )

    def testS15CancellationWithReturnTime(self):
        with self.assertRaisesRegex(
            ValueError,
            "Cancelled and no-show bookings cannot have a return time."
        ):
            self.makeInvoice(
                bookingStatus="cancelled", cancelTime=self.startTime
            )

    def testS16CompletedWithPromo(self):
        invoice = self.makeInvoice()

        self.assertEqual(invoice["finalTimeCharge"], Decimal("27.36"))
        self.assertEqual(invoice["mileageCharge"], Decimal("6.00"))
        self.assertEqual(invoice["lateFee"], Decimal("6.00"))
        self.assertEqual(invoice["total"], Decimal("39.36"))
        self.assertTrue(Path(invoice["invoicePath"]).is_file())

    def testS17CompletedWithoutPromo(self):
        invoice = self.makeInvoice(
            promoCode=None, invoiceDir=Path(self.tempDir.name)
        )

        self.assertIsNone(invoice["promoCode"])
        self.assertEqual(invoice["promoDiscount"], Decimal("0.00"))
        self.assertEqual(invoice["total"], Decimal("42.40"))
        self.assertIn("Promo code: Not used", invoice["invoiceText"])

    def testS18Cancelled(self):
        invoice = self.makeInvoice(
            bookingStatus="cancelled",
            returnTime=None,
            cancelTime=self.startTime - timedelta(hours=12)
        )

        self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
        self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
        self.assertEqual(invoice["lateFee"], Decimal("0.00"))
        self.assertEqual(invoice["cancelFee"], Decimal("6.84"))
        self.assertEqual(invoice["total"], Decimal("6.84"))

    def testS19NoShow(self):
        invoice = self.makeInvoice(
            bookingStatus="noshow",
            returnTime=None,
            cancelTime=self.startTime
        )

        self.assertEqual(invoice["cancelFee"], Decimal("27.36"))
        self.assertEqual(invoice["total"], Decimal("27.36"))

    def testS20AwareTimes(self):
        plusTwo = timezone(timedelta(hours=2))
        invoice = self.makeInvoice(
            startTime=self.startTime.replace(tzinfo=plusTwo),
            endTime=self.endTime.replace(tzinfo=plusTwo),
            returnTime=datetime(2026, 12, 23, 17, 16, tzinfo=timezone.utc)
        )

        self.assertEqual(invoice["lateFee"], Decimal("6.00"))
        self.assertEqual(invoice["total"], Decimal("39.36"))