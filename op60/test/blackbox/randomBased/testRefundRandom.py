import json
import random
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice, recordPayment, recordRefund


class refundRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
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

    def testRandomRefunds(self):
        methods = [("card", "card"), ("bank transfer", "bankTransfer")]

        for sample in range(10):
            invoice = self.makeInvoice(endMileage=self.rng.randint(1000, 1200))
            method, expectedMethod = self.rng.choice(methods)
            payment = self.makePayment(
                invoiceId=invoice["invoiceId"],
                amount=invoice["total"],
                paymentMethod=method
            )
            amount = Decimal(self.rng.randint(1, int(invoice["total"] * 100))) / 100

            with self.subTest(amount=amount, method=method, sample=sample):
                refund = self.makeRefund(
                    invoiceId=" " + invoice["invoiceId"].lower() + " ",
                    amount=amount,
                    reason="Adjustment " + str(self.rng.randint(1000, 9999))
                )
                self.assertEqual(refund["status"], "refunded")
                self.assertEqual(refund["amount"], amount)
                self.assertEqual(refund["totalRefunded"], amount)
                self.assertEqual(refund["remainingAmount"], invoice["total"] - amount)
                self.assertEqual(refund["paymentMethod"], expectedMethod)
                self.assertEqual(refund["paymentId"], payment["paymentId"])
                self.assertEqual(
                    Path(refund["refundPath"]).read_text(encoding="utf-8"),
                    refund["refundText"]
                )

    def testRandomRefundSequences(self):
        for sample in range(5):
            invoice = self.makeInvoice()
            self.makePayment(invoiceId=invoice["invoiceId"])
            totalPence = 0

            with self.subTest(sample=sample):
                for attempt in range(self.rng.randint(2, 4)):
                    amountPence = self.rng.randint(1, 500)
                    totalPence += amountPence
                    refund = self.makeRefund(
                        invoiceId=invoice["invoiceId"],
                        amount=Decimal(amountPence) / 100
                    )
                    expectedTotal = Decimal(totalPence) / 100
                    self.assertEqual(refund["totalRefunded"], expectedTotal)
                    self.assertEqual(
                        refund["remainingAmount"], Decimal("39.36") - expectedTotal
                    )

                final = self.makeRefund(
                    invoiceId=invoice["invoiceId"],
                    amount=Decimal("39.36") - Decimal(totalPence) / 100
                )
                self.assertEqual(final["totalRefunded"], Decimal("39.36"))
                self.assertEqual(final["remainingAmount"], Decimal("0.00"))

                with self.assertRaisesRegex(ValueError, "exceeds"):
                    self.makeRefund(invoiceId=invoice["invoiceId"], amount=1)

    def testRandomInvalidInputs(self):
        cases = [
            (
                "invoiceId", [None, True, 123, "", "   "],
                "Invoice ID must be non-empty text"
            ),
            (
                "invoiceId", ["BAD", "INV-../bad", "INV-"],
                "Invalid invoice ID"
            ),
            (
                "amount", [None, True, False, "10.00"],
                "Refund amount must be a number"
            ),
            (
                "amount", [float("nan"), float("inf"), 0, -1, -100],
                "finite and greater than zero"
            ),
            (
                "amount", [Decimal("0.001"), Decimal("1.005"), Decimal("10.001")],
                "whole pence"
            ),
            (
                "amount", [40, 50, 100],
                "exceeds"
            ),
            (
                "reason", [None, True, 123, "", "   "],
                "Refund reason must be non-empty text"
            ),
            (
                "invoiceId", ["INV-MISSING1", "INV-MISSING2"],
                "No successful payment"
            )
        ]

        for field, invalidValues, message in cases:
            for sample in range(5):
                value = self.rng.choice(invalidValues)

                with self.subTest(field=field, value=value, sample=sample):
                    with self.assertRaisesRegex(ValueError, message):
                        self.makeRefund(**{field: value})

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])

    def testRandomUnavailablePayments(self):
        cases = [
            ("declined", "No successful payment"),
            ("settled", "matching successful payment")
        ]

        for status, message in cases:
            for sample in range(3):
                invoice = self.makeInvoice()

                if status == "settled":
                    invoice = self.makeInvoice(
                        bookingStatus="cancelled",
                        returnTime=None,
                        cancelTime=self.startTime - timedelta(
                            hours=self.rng.randint(24, 168)
                        )
                    )

                self.makePayment(
                    invoiceId=invoice["invoiceId"],
                    amount=invoice["total"],
                    success=False
                )

                with self.subTest(status=status, sample=sample):
                    with self.assertRaisesRegex(ValueError, message):
                        self.makeRefund(invoiceId=invoice["invoiceId"])

    def testRandomInvalidPaymentData(self):
        paymentPath = Path(self.payment["paymentPath"])
        saved = json.loads(paymentPath.read_text(encoding="utf-8"))

        for sample in range(3):
            suffix = str(self.rng.randint(1000, 9999))
            cases = [
                ("{invalid" + suffix, "Invalid payment record"),
                ("{}", "Invalid payment record"),
                (
                    json.dumps(saved | {"paidAmount": "invalid" + suffix}),
                    "Invalid payment record"
                ),
                (
                    json.dumps(saved | {"invoiceId": "INV-WRONG" + suffix}),
                    "matching successful payment"
                )
            ]

            for paymentText, message in cases:
                with self.subTest(paymentText=paymentText, sample=sample):
                    paymentPath.write_text(paymentText, encoding="utf-8")

                    with self.assertRaisesRegex(ValueError, message):
                        self.makeRefund()

        self.assertEqual(list(self.refundDir.rglob("*.txt")), [])