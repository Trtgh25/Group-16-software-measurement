import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice


class invoiceConcolicTests(unittest.TestCase):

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

    def testC01CompletedSeed(self):
        invoice = self.makeInvoice()

        self.assertEqual(invoice["finalTimeCharge"], Decimal("27.36"))
        self.assertEqual(invoice["mileageCharge"], Decimal("6.00"))
        self.assertEqual(invoice["lateFee"], Decimal("6.00"))
        self.assertEqual(invoice["total"], Decimal("39.36"))
        self.assertTrue(Path(invoice["invoicePath"]).is_file())

    def testC02FlipPromoPresence(self):
        invoice = self.makeInvoice(promoCode=None)

        self.assertIsNone(invoice["promoCode"])
        self.assertEqual(invoice["promoDiscount"], Decimal("0.00"))
        self.assertEqual(invoice["total"], Decimal("42.40"))

    def testC03FlipCompletedStatus(self):
        invoice = self.makeInvoice(
            bookingStatus="cancelled",
            returnTime=None,
            cancelTime=self.startTime
        )

        self.assertEqual(invoice["billedTimeCharge"], Decimal("0.00"))
        self.assertEqual(invoice["mileageCharge"], Decimal("0.00"))
        self.assertEqual(invoice["lateFee"], Decimal("0.00"))
        self.assertEqual(invoice["cancelFee"], Decimal("27.36"))
        self.assertEqual(invoice["total"], Decimal("27.36"))

    def testC04FlipNoShowStatus(self):
        invoice = self.makeInvoice(
            bookingStatus="noshow",
            returnTime=None,
            cancelTime=self.startTime
        )

        self.assertEqual(invoice["bookingStatus"], "noshow")
        self.assertEqual(invoice["cancelFee"], Decimal("27.36"))
        self.assertEqual(invoice["total"], Decimal("27.36"))
        self.assertIn("Status: No-show", invoice["invoiceText"])

    def testC05FlipTimeZoneAwareness(self):
        invoice = self.makeInvoice(
            startTime=self.startTime.replace(tzinfo=timezone.utc),
            endTime=self.endTime.replace(tzinfo=timezone.utc),
            returnTime=self.booking["returnTime"].replace(tzinfo=timezone.utc)
        )

        self.assertEqual(invoice["lateFee"], Decimal("6.00"))
        self.assertEqual(invoice["total"], Decimal("39.36"))

    def testC06FlipReturnBeforeStart(self):
        with self.assertRaisesRegex(
            ValueError, "Return time cannot be before booking start."
        ):
            self.makeInvoice(
                returnTime=self.startTime - timedelta(seconds=1)
            )

    def testC07FlipCompletedCancellationTime(self):
        with self.assertRaisesRegex(
            ValueError, "Completed bookings cannot have a cancellation time."
        ):
            self.makeInvoice(cancelTime=self.startTime)

    def testC08FlipCancellationReturnTime(self):
        with self.assertRaisesRegex(
            ValueError,
            "Cancelled and no-show bookings cannot have a return time."
        ):
            self.makeInvoice(
                bookingStatus="cancelled", cancelTime=self.startTime
            )

    def testC09FlipBlankDirectory(self):
        with self.assertRaisesRegex(
            ValueError, "Invoice directory cannot be blank."
        ):
            self.makeInvoice(invoiceDir="   ")

    def testC10FlipDirectoryType(self):
        with self.assertRaisesRegex(
            ValueError, "Invoice directory must be text or a Path."
        ):
            self.makeInvoice(invoiceDir=None)

    def testC11FlipBookingDateTime(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            self.makeInvoice(bookingDate=datetime(2026, 12, 20))

    def testC12FlipBookingDateType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking date must be a date without a time."
        ):
            self.makeInvoice(bookingDate=None)

    def testC13FlipKnownStatus(self):
        with self.assertRaisesRegex(
            ValueError, "Unknown booking status."
        ):
            self.makeInvoice(bookingStatus="active")

    def testC14FlipStatusType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking status must be text."
        ):
            self.makeInvoice(bookingStatus=None)

    def testC15FlipMemberLineBreak(self):
        with self.assertRaisesRegex(
            ValueError, "Member ID must be on one line."
        ):
            self.makeInvoice(memberId="M\n001")

    def testC16FlipMemberBlank(self):
        with self.assertRaisesRegex(
            ValueError, "Member ID must be non-empty text."
        ):
            self.makeInvoice(memberId="   ")

    def testC17FlipMemberType(self):
        with self.assertRaisesRegex(
            ValueError, "Member ID must be non-empty text."
        ):
            self.makeInvoice(memberId=None)

    def testC18FlipBookingLineBreak(self):
        with self.assertRaisesRegex(
            ValueError, "Booking ID must be on one line."
        ):
            self.makeInvoice(bookingId="BK\n001")

    def testC19FlipBookingBlank(self):
        with self.assertRaisesRegex(
            ValueError, "Booking ID must be non-empty text."
        ):
            self.makeInvoice(bookingId="   ")

    def testC20FlipBookingType(self):
        with self.assertRaisesRegex(
            ValueError, "Booking ID must be non-empty text."
        ):
            self.makeInvoice(bookingId=None)

    def testC21FlipDirectoryStringCheck(self):
        invoice = self.makeInvoice(
            invoiceDir=Path(self.tempDir.name)
        )

        self.assertTrue(Path(invoice["invoicePath"]).is_file())
        self.assertEqual(invoice["total"], Decimal("39.36"))