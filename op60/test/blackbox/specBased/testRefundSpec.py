import json
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice, recordPayment, recordRefund


class refundSpecTests(unittest.TestCase):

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

    def testFullRefund(self):
        refund = self.makeRefund(amount=Decimal("39.36"))

        self.assertEqual(refund["status"], "refunded")
        self.assertEqual(refund["amount"], Decimal("39.36"))
        self.assertEqual(refund["totalRefunded"], Decimal("39.36"))
        self.assertEqual(refund["remainingAmount"], Decimal("0.00"))

    def testPartialRefunds(self):
        cases = [
            ("10.00", "10.00", "29.36"),
            ("20.00", "30.00", "9.36"),
            ("9.36", "39.36", "0.00")
        ]
        refundIds = set()

        for amount, total, remaining in cases:
            with self.subTest(amount=amount):
                refund = self.makeRefund(amount=Decimal(amount))
                refundIds.add(refund["refundId"])
                self.assertEqual(refund["amount"], Decimal(amount))
                self.assertEqual(refund["totalRefunded"], Decimal(total))
                self.assertEqual(refund["remainingAmount"], Decimal(remaining))

        self.assertEqual(len(refundIds), 3)
        self.assertEqual(len(list(self.refundDir.rglob("*.txt"))), 3)

    def testMethodsAndNumericAmounts(self):
        cases = [
            ("card", 10, "card"),
            (" CARD ", 10.0, "card"),
            ("bank transfer", Decimal("10.00"), "bankTransfer"),
            ("bankTransfer", Decimal("10.0000"), "bankTransfer")
        ]

        for method, amount, expectedMethod in cases:
            with self.subTest(method=method, amount=amount):
                invoice = self.makeInvoice()
                self.makePayment(
                    invoiceId=invoice["invoiceId"], paymentMethod=method
                )
                refund = self.makeRefund(
                    invoiceId=invoice["invoiceId"], amount=amount
                )
                self.assertEqual(refund["amount"], Decimal("10.00"))
                self.assertEqual(refund["paymentMethod"], expectedMethod)
                self.assertEqual(refund["remainingAmount"], Decimal("29.36"))

    def testExcessRefunds(self):
        for amount in [Decimal("39.37"), 100]:
            with self.subTest(amount=amount):
                with self.assertRaisesRegex(ValueError, "exceeds"):
                    self.makeRefund(amount=amount)

        self.makeRefund()

        with self.assertRaisesRegex(ValueError, "exceeds"):
            self.makeRefund(amount=Decimal("29.37"))

        self.makeRefund(amount=Decimal("29.36"))

        with self.assertRaisesRegex(ValueError, "exceeds"):
            self.makeRefund(amount=Decimal("0.01"))

        self.assertEqual(len(list(self.refundDir.rglob("*.txt"))), 2)

    def testFormatting(self):
        refund = self.makeRefund(
            invoiceId=" " + self.invoice["invoiceId"].lower() + " ",
            reason="  Booking adjustment  "
        )

        self.assertEqual(refund["invoiceId"], self.invoice["invoiceId"])
        self.assertEqual(refund["reason"], "Booking adjustment")

    def testInvalidInputs(self):
        cases = [
            ({"invoiceId": None}, "Invoice ID must be non-empty text"),
            ({"invoiceId": "   "}, "Invoice ID must be non-empty text"),
            ({"invoiceId": "BAD"}, "Invalid invoice ID"),
            ({"invoiceId": "INV-../bad"}, "Invalid invoice ID"),
            ({"amount": True}, "Refund amount must be a number"),
            ({"amount": "10.00"}, "Refund amount must be a number"),
            ({"amount": 0}, "finite and greater than zero"),
            ({"amount": -1}, "finite and greater than zero"),
            ({"amount": float("nan")}, "finite and greater than zero"),
            ({"amount": float("inf")}, "finite and greater than zero"),
            ({"amount": Decimal("0.001")}, "whole pence"),
            ({"amount": Decimal("1.005")}, "whole pence"),
            ({"reason": None}, "Refund reason must be non-empty text"),
            ({"reason": "   "}, "Refund reason must be non-empty text")
        ]

        for changes, message in cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    self.makeRefund(**changes)

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testMissingOrDeclinedPayment(self):
        for declined in [False, True]:
            with self.subTest(declined=declined):
                invoice = self.makeInvoice()

                if declined:
                    self.makePayment(
                        invoiceId=invoice["invoiceId"], success=False
                    )

                with self.assertRaisesRegex(ValueError, "No successful payment"):
                    self.makeRefund(invoiceId=invoice["invoiceId"])

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testZeroSettlement(self):
        invoice = self.makeInvoice(
            bookingStatus="cancelled",
            returnTime=None,
            cancelTime=self.startTime - timedelta(hours=48)
        )
        payment = self.makePayment(invoiceId=invoice["invoiceId"], amount=0)

        self.assertEqual(payment["status"], "settled")

        with self.assertRaisesRegex(ValueError, "matching successful payment"):
            self.makeRefund(invoiceId=invoice["invoiceId"])

    def testSavedRecord(self):
        paymentPath = Path(self.payment["paymentPath"])
        paymentText = paymentPath.read_text(encoding="utf-8")
        refund = self.makeRefund()
        refundPath = Path(refund["refundPath"])
        savedText = refundPath.read_text(encoding="utf-8")
        saved = json.loads(savedText)

        self.assertEqual(refundPath.parent, self.refundDir / self.invoice["invoiceId"])
        self.assertEqual(savedText, refund["refundText"])

        for field in [
            "refundId", "invoiceId", "paymentId", "paymentMethod",
            "refundDate", "reason", "currency", "status"
        ]:
            with self.subTest(field=field):
                self.assertEqual(saved[field], refund[field])

        for field, expected in [
            ("paidAmount", "39.36"), ("amount", "10.00"),
            ("totalRefunded", "10.00"), ("remainingAmount", "29.36")
        ]:
            with self.subTest(field=field):
                self.assertEqual(saved[field], expected)
                self.assertIsInstance(refund[field], Decimal)

        self.assertEqual(refund["paymentId"], self.payment["paymentId"])
        self.assertEqual(refund["currency"], "GBP")
        self.assertTrue(refund["refundId"].startswith("REF-"))
        self.assertIsNotNone(datetime.fromisoformat(refund["refundDate"]).tzinfo)
        self.assertEqual(paymentPath.read_text(encoding="utf-8"), paymentText)

    def testInvalidPaymentRecord(self):
        paymentPath = Path(self.payment["paymentPath"])
        saved = json.loads(paymentPath.read_text(encoding="utf-8"))
        cases = [
            ("invalid json", "Invalid payment record"),
            ("{}", "Invalid payment record"),
            (json.dumps(saved | {"paidAmount": "invalid"}), "Invalid payment record"),
            (
                json.dumps(saved | {"invoiceId": "INV-WRONG"}),
                "matching successful payment"
            )
        ]

        for paymentText, message in cases:
            with self.subTest(paymentText=paymentText):
                paymentPath.write_text(paymentText, encoding="utf-8")

                with self.assertRaisesRegex(ValueError, message):
                    self.makeRefund()

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testIndependentInvoices(self):
        self.makeRefund(amount=Decimal("39.36"))
        invoice = self.makeInvoice()
        self.makePayment(invoiceId=invoice["invoiceId"])
        refund = self.makeRefund(invoiceId=invoice["invoiceId"])

        self.assertEqual(refund["totalRefunded"], Decimal("10.00"))
        self.assertEqual(refund["remainingAmount"], Decimal("29.36"))