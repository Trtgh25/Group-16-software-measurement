import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice, recordPayment


class paymentSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.tempDir = TemporaryDirectory()
        self.addCleanup(self.tempDir.cleanup)
        self.rootDir = Path(self.tempDir.name)
        self.invoiceDir = self.rootDir / "invoices"
        self.paymentDir = self.rootDir / "payments"
        self.startTime = datetime(2026, 12, 24, 9, 0)
        self.endTime = self.startTime + timedelta(hours=10)
        self.booking = {
            "bookingId": "BK008",
            "memberId": "M001",
            "carCategory": "economy",
            "startTime": self.startTime,
            "endTime": self.endTime,
            "bookingDate": date(2026, 12, 20),
            "membershipLevel": "silver",
            "promoCode": "SAVE10",
            "startMileage": 1000,
            "endMileage": 1050,
            "returnTime": self.endTime + timedelta(minutes=16),
            "invoiceDir": self.invoiceDir
        }
        self.invoice = self.makeInvoice()
        self.invoicePath = Path(self.invoice["invoicePath"])
        self.invoiceText = self.invoicePath.read_text(encoding="utf-8")

    def makeInvoice(self, **changes):
        booking = self.booking.copy()
        booking.update(changes)
        return createInvoice(**booking)

    def makePayment(self, **changes):
        details = {
            "invoiceId": self.invoice["invoiceId"],
            "amount": self.invoice["total"],
            "paymentMethod": "card",
            "success": True,
            "invoiceDir": self.invoiceDir,
            "paymentDir": self.paymentDir
        }
        details.update(changes)
        return recordPayment(**details)

    def testS01InputValidationPaths(self):
        cases = [
            ({"invoiceId": None}, "Invoice ID must be non-empty text."),
            ({"invoiceId": "   "}, "Invoice ID must be non-empty text."),
            ({"invoiceId": "BAD"}, "Invalid invoice ID."),
            ({"invoiceId": "INV-../bad"}, "Invalid invoice ID."),
            ({"amount": True}, "Payment amount must be a number."),
            ({"amount": "39.36"}, "Payment amount must be a number."),
            (
                {"amount": float("nan")},
                "Payment amount must be finite and non-negative."
            ),
            (
                {"amount": -1},
                "Payment amount must be finite and non-negative."
            ),
            ({"paymentMethod": None}, "Payment method must be text."),
            ({"paymentMethod": "cash"}, "Payment method must be card or bank transfer."),
            ({"success": "False"}, "Success flag must be a boolean.")
        ]

        for changes, message in cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    self.makePayment(**changes)

        self.assertEqual(list(self.paymentDir.glob("*.txt")), [])

    def testS02MissingInvoice(self):
        with self.assertRaisesRegex(ValueError, "Invoice does not exist."):
            self.makePayment(invoiceId="INV-" + "0" * 32)

    def testS03InvalidInvoicePaths(self):
        cases = [
            (
                "Invoice ID: " + self.invoice["invoiceId"],
                "Invoice ID: INV-" + "0" * 32
            ),
            ("Total due: GBP 39.36", "Total due: GBP invalid"),
            ("Member ID: M001\n", "")
        ]

        for original, replacement in cases:
            with self.subTest(replacement=replacement):
                self.invoicePath.write_text(
                    self.invoiceText.replace(original, replacement),
                    encoding="utf-8"
                )

                with self.assertRaisesRegex(ValueError, "Invalid invoice file."):
                    self.makePayment()

        self.assertEqual(list(self.paymentDir.glob("*.txt")), [])

    def testS04AmountMismatch(self):
        with self.assertRaisesRegex(
            ValueError, "Payment amount must match the invoice total."
        ):
            self.makePayment(amount=1)

    def testS05AlreadySettled(self):
        self.makePayment()

        with self.assertRaisesRegex(
            ValueError, "Invoice has already been settled."
        ):
            self.makePayment()

    def testS06Paid(self):
        payment = self.makePayment(paymentMethod="bankTransfer")

        self.assertEqual(payment["status"], "paid")
        self.assertEqual(payment["paidAmount"], Decimal("39.36"))
        self.assertTrue(Path(payment["paymentPath"]).is_file())

    def testS07Declined(self):
        payment = self.makePayment(success=False)

        self.assertEqual(payment["status"], "declined")
        self.assertEqual(payment["paidAmount"], Decimal("0.00"))

    def testS08ZeroInvoice(self):
        invoice = self.makeInvoice(
            bookingStatus="cancelled",
            returnTime=None,
            cancelTime=self.startTime - timedelta(hours=48)
        )
        payment = self.makePayment(
            invoiceId=invoice["invoiceId"], amount=0, success=False
        )

        self.assertEqual(payment["status"], "settled")
        self.assertEqual(payment["paymentMethod"], "notRequired")
        self.assertEqual(payment["paidAmount"], Decimal("0.00"))