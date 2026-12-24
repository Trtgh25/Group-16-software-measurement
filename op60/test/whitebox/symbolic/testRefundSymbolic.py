import json
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice, recordPayment, recordRefund


class refundSymbolicTests(unittest.TestCase):

    def setUp(self):
        self.tempDir = TemporaryDirectory()
        self.addCleanup(self.tempDir.cleanup)
        self.rootDir = Path(self.tempDir.name)
        self.invoiceDir = self.rootDir / "invoices"
        self.paymentDir = self.rootDir / "payments"
        self.refundDir = self.rootDir / "refunds"
        self.startTime = datetime(2026, 12, 24, 9, 0)
        self.endTime = self.startTime + timedelta(hours=10)
        self.booking = {
            "bookingId": "BK009",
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
        self.payment = self.makePayment()

    def makeInvoice(self, **changes):
        booking = self.booking.copy()
        booking.update(changes)
        return createInvoice(**booking)

    def makePayment(self, **changes):
        details = {
            "invoiceId": self.invoice["invoiceId"],
            "amount": self.invoice["total"],
            "invoiceDir": self.invoiceDir,
            "paymentDir": self.paymentDir
        }
        details.update(changes)
        return recordPayment(**details)

    def makeRefund(self, **changes):
        details = {
            "invoiceId": self.invoice["invoiceId"],
            "amount": Decimal("10.00"),
            "reason": "Booking adjustment",
            "paymentDir": self.paymentDir,
            "refundDir": self.refundDir
        }
        details.update(changes)
        return recordRefund(**details)

    def testS01InputValidationPaths(self):
        cases = [
            ({"invoiceId": None}, "Invoice ID must be non-empty text"),
            ({"invoiceId": "   "}, "Invoice ID must be non-empty text"),
            ({"invoiceId": "BAD"}, "Invalid invoice ID"),
            ({"invoiceId": "INV-../bad"}, "Invalid invoice ID"),
            ({"amount": True}, "Refund amount must be a number"),
            ({"amount": "10.00"}, "Refund amount must be a number"),
            ({"amount": float("nan")}, "finite and greater than zero"),
            ({"amount": 0}, "finite and greater than zero"),
            ({"amount": -1}, "finite and greater than zero"),
            ({"reason": None}, "Refund reason must be non-empty text"),
            ({"reason": "   "}, "Refund reason must be non-empty text")
        ]

        for changes, message in cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeRefund(**changes)

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testS02MissingPayment(self):
        with self.assertRaisesRegex(ValueError, "No successful payment"):
            self.makeRefund(invoiceId="INV-" + "0" * 32)

    def testS03InvalidPaymentPaths(self):
        paymentPath = Path(self.payment["paymentPath"])
        saved = json.loads(paymentPath.read_text(encoding="utf-8"))
        cases = [
            "invalid json",
            "{}",
            json.dumps(saved | {"paidAmount": "invalid"})
        ]

        for paymentText in cases:
            with self.subTest(paymentText=paymentText):
                paymentPath.write_text(paymentText, encoding="utf-8")

                with self.assertRaisesRegex(ValueError, "Invalid payment record"):
                    self.makeRefund()

    def testS04IneligiblePaymentPaths(self):
        paymentPath = Path(self.payment["paymentPath"])
        saved = json.loads(paymentPath.read_text(encoding="utf-8"))
        cases = [
            ("invoiceId", "INV-WRONG"),
            ("status", "declined"),
            ("paidAmount", "NaN"),
            ("paidAmount", "0.00")
        ]

        for field, value in cases:
            with self.subTest(field=field, value=value):
                changed = saved.copy()
                changed[field] = value
                paymentPath.write_text(json.dumps(changed), encoding="utf-8")

                with self.assertRaisesRegex(
                    ValueError, "matching successful payment"
                ):
                    self.makeRefund()

    def testS05ExceedsBalance(self):
        self.makeRefund()

        with self.assertRaisesRegex(ValueError, "exceeds"):
            self.makeRefund(amount=Decimal("29.37"))

        self.assertEqual(len(list(self.refundDir.rglob("*.txt"))), 1)

    def testS06FractionalPence(self):
        with self.assertRaisesRegex(ValueError, "whole pence"):
            self.makeRefund(amount=Decimal("1.005"))

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testS07NoPreviousRefund(self):
        refund = self.makeRefund()

        self.assertEqual(refund["status"], "refunded")
        self.assertEqual(refund["amount"], Decimal("10.00"))
        self.assertEqual(refund["totalRefunded"], Decimal("10.00"))
        self.assertEqual(refund["remainingAmount"], Decimal("29.36"))
        self.assertTrue(Path(refund["refundPath"]).is_file())

    def testS08PreviousRefund(self):
        first = self.makeRefund()
        second = self.makeRefund(amount=Decimal("29.36"))

        self.assertEqual(second["amount"], Decimal("29.36"))
        self.assertEqual(second["totalRefunded"], Decimal("39.36"))
        self.assertEqual(second["remainingAmount"], Decimal("0.00"))
        self.assertNotEqual(first["refundId"], second["refundId"])