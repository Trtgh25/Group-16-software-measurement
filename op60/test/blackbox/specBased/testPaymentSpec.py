import json
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from pricing import createInvoice, recordPayment


class paymentSpecTests(unittest.TestCase):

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

    def testSuccessfulMethods(self):
        cases = [
            ("card", Decimal("39.36"), "card"),
            (" CARD ", 39.36, "card"),
            ("bank transfer", Decimal("39.36"), "bankTransfer"),
            ("bankTransfer", Decimal("39.3600"), "bankTransfer")
        ]

        for method, amount, expectedMethod in cases:
            with self.subTest(method=method):
                invoice = self.makeInvoice()
                payment = self.makePayment(
                    invoiceId=invoice["invoiceId"],
                    amount=amount,
                    paymentMethod=method
                )
                self.assertEqual(payment["status"], "paid")
                self.assertEqual(payment["paymentMethod"], expectedMethod)
                self.assertEqual(payment["paidAmount"], Decimal("39.36"))

    def testDeclineAndRetry(self):
        first = self.makePayment(success=False)
        second = self.makePayment(success=False)
        paid = self.makePayment(paymentMethod="bankTransfer")

        self.assertEqual(first["status"], "declined")
        self.assertEqual(second["status"], "declined")
        self.assertEqual(first["paidAmount"], Decimal("0.00"))
        self.assertEqual(second["paidAmount"], Decimal("0.00"))
        self.assertNotEqual(first["paymentId"], second["paymentId"])
        self.assertEqual(paid["status"], "paid")
        self.assertEqual(paid["paidAmount"], Decimal("39.36"))
        self.assertEqual(len(list(self.paymentDir.glob("*.txt"))), 3)

    def testAlreadyPaid(self):
        self.makePayment()

        with self.assertRaisesRegex(
            ValueError, "Invoice has already been settled."
        ):
            self.makePayment()

        self.assertEqual(len(list(self.paymentDir.glob("*.txt"))), 1)

    def testZeroInvoice(self):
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

        with self.assertRaisesRegex(
            ValueError, "Invoice has already been settled."
        ):
            self.makePayment(invoiceId=invoice["invoiceId"], amount=0)

    def testSavedRecord(self):
        payment = self.makePayment()
        paymentPath = Path(payment["paymentPath"])
        saved = json.loads(paymentPath.read_text(encoding="utf-8"))

        self.assertEqual(paymentPath.parent, self.paymentDir.resolve())
        self.assertEqual(saved["invoiceId"], self.invoice["invoiceId"])
        self.assertEqual(saved["bookingId"], "BK008")
        self.assertEqual(saved["memberId"], "M001")
        self.assertEqual(saved["status"], "paid")
        self.assertEqual(saved["currency"], "GBP")

        for field in ["invoiceTotal", "amount", "paidAmount"]:
            with self.subTest(field=field):
                self.assertEqual(saved[field], "39.36")
                self.assertEqual(payment[field], Decimal("39.36"))

    def testInvoiceIdFormatting(self):
        payment = self.makePayment(
            invoiceId=" " + self.invoice["invoiceId"].lower() + " "
        )

        self.assertEqual(payment["invoiceId"], self.invoice["invoiceId"])
        self.assertEqual(payment["status"], "paid")

    def testInvalidInputs(self):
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

    def testFullAmountRequired(self):
        for amount in [0, 1, 39.35, 39.37, Decimal("39.359")]:
            with self.subTest(amount=amount):
                with self.assertRaisesRegex(
                    ValueError, "Payment amount must match the invoice total."
                ):
                    self.makePayment(amount=amount)

        self.assertEqual(list(self.paymentDir.glob("*.txt")), [])

    def testMissingInvoice(self):
        with self.assertRaisesRegex(ValueError, "Invoice does not exist."):
            self.makePayment(invoiceId="INV-" + "0" * 32)

    def testInvalidInvoice(self):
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

    def testNumericAmounts(self):
        endTime = self.startTime + timedelta(hours=1)
        invoice = self.makeInvoice(
            endTime=endTime,
            membershipLevel="basic",
            promoCode=None,
            endMileage=1000,
            returnTime=endTime
        )

        for amount in [4, 4.0, Decimal("4.00")]:
            with self.subTest(amount=amount):
                payment = self.makePayment(
                    invoiceId=invoice["invoiceId"],
                    amount=amount,
                    success=False
                )
                self.assertEqual(str(payment["amount"]), "4.00")

    def testIndependentInvoices(self):
        first = self.makePayment()
        invoice = self.makeInvoice(
            bookingId="BK009", memberId="M002", membershipLevel="gold"
        )
        second = self.makePayment(
            invoiceId=invoice["invoiceId"], amount=invoice["total"]
        )

        self.assertEqual(first["status"], "paid")
        self.assertEqual(second["status"], "paid")
        self.assertNotEqual(first["paymentId"], second["paymentId"])
        self.assertEqual(second["memberId"], "M002")
        self.assertEqual(second["paidAmount"], Decimal("37.92"))