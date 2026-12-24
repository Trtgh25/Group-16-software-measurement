import random
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pricing import createInvoice, recordPayment


class paymentRandomTests(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(60)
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

    def testRandomOutcomes(self):
        cases = [(True, "paid"), (False, "declined")]
        methods = [
            ("card", "card"),
            (" CARD ", "card"),
            ("bank transfer", "bankTransfer"),
            ("bankTransfer", "bankTransfer")
        ]

        for success, expectedStatus in cases:
            for sample in range(10):
                invoice = self.makeInvoice(
                    endMileage=self.rng.randint(1000, 1200)
                )
                method, expectedMethod = self.rng.choice(methods)

                with self.subTest(success=success, method=method, sample=sample):
                    payment = self.makePayment(
                        invoiceId=" " + invoice["invoiceId"].lower() + " ",
                        amount=invoice["total"],
                        paymentMethod=method,
                        success=success
                    )
                    expectedPaid = invoice["total"] if success else Decimal("0.00")
                    self.assertEqual(payment["status"], expectedStatus)
                    self.assertEqual(payment["paymentMethod"], expectedMethod)
                    self.assertEqual(payment["paidAmount"], expectedPaid)
                    self.assertEqual(
                        Path(payment["paymentPath"]).read_text(encoding="utf-8"),
                        payment["paymentText"]
                    )

    def testRandomRetries(self):
        for sample in range(5):
            invoice = self.makeInvoice(
                endMileage=self.rng.randint(1000, 1200)
            )
            details = {
                "invoiceId": invoice["invoiceId"],
                "amount": invoice["total"]
            }

            with self.subTest(sample=sample):
                for attempt in range(self.rng.randint(1, 3)):
                    declined = self.makePayment(**details, success=False)
                    self.assertEqual(declined["status"], "declined")
                    self.assertEqual(declined["paidAmount"], Decimal("0.00"))

                paid = self.makePayment(**details)
                self.assertEqual(paid["status"], "paid")
                self.assertEqual(paid["paidAmount"], invoice["total"])

                with self.assertRaisesRegex(
                    ValueError, "Invoice has already been settled."
                ):
                    self.makePayment(**details)

    def testRandomZeroInvoices(self):
        for sample in range(5):
            invoice = self.makeInvoice(
                bookingStatus="cancelled",
                returnTime=None,
                cancelTime=self.startTime - timedelta(
                    hours=self.rng.randint(24, 168)
                )
            )

            with self.subTest(sample=sample):
                payment = self.makePayment(
                    invoiceId=invoice["invoiceId"],
                    amount=0,
                    success=self.rng.choice([True, False])
                )
                self.assertEqual(payment["status"], "settled")
                self.assertEqual(payment["paymentMethod"], "notRequired")
                self.assertEqual(payment["paidAmount"], Decimal("0.00"))

    def testRandomInvalidInputs(self):
        cases = [
            (
                "invoiceId", [None, True, 123, "", "   "],
                "Invoice ID must be non-empty text."
            ),
            (
                "invoiceId", ["BAD", "INV-../bad", "INV-"],
                "Invalid invoice ID."
            ),
            (
                "amount", [None, True, False, "39.36"],
                "Payment amount must be a number."
            ),
            (
                "amount", [float("nan"), float("inf"), -1, -100],
                "Payment amount must be finite and non-negative."
            ),
            (
                "paymentMethod", [None, True, 123],
                "Payment method must be text."
            ),
            (
                "paymentMethod", ["cash", "paypal", ""],
                "Payment method must be card or bank transfer."
            ),
            (
                "success", [None, 0, 1, "False"],
                "Success flag must be a boolean."
            ),
            (
                "amount", [0, 1, 39.35, 39.37],
                "Payment amount must match the invoice total."
            ),
            (
                "invoiceId", ["INV-MISSING1", "INV-MISSING2"],
                "Invoice does not exist."
            )
        ]

        for field, invalidValues, message in cases:
            for sample in range(5):
                value = self.rng.choice(invalidValues)

                with self.subTest(field=field, value=value, sample=sample):
                    with self.assertRaisesRegex(ValueError, message):
                        self.makePayment(**{field: value})

        self.assertEqual(list(self.paymentDir.glob("*.txt")), [])

    def testRandomInvalidInvoiceData(self):
        for sample in range(3):
            cases = [
                (
                    "Invoice ID: " + self.invoice["invoiceId"],
                    "Invoice ID: INV-WRONG" + str(self.rng.randint(1000, 9999))
                ),
                (
                    "Total due: GBP 39.36",
                    "Total due: GBP invalid" + str(self.rng.randint(1000, 9999))
                ),
                (
                    self.rng.choice(["Member ID: M001\n", "Booking ID: BK008\n"]),
                    ""
                )
            ]

            for original, replacement in cases:
                with self.subTest(replacement=replacement, sample=sample):
                    self.invoicePath.write_text(
                        self.invoiceText.replace(original, replacement),
                        encoding="utf-8"
                    )

                    with self.assertRaisesRegex(ValueError, "Invalid invoice file."):
                        self.makePayment()

        self.assertEqual(list(self.paymentDir.glob("*.txt")), [])