import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Condition(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.start = datetime.now() + timedelta(days=3)
        self.end = self.start + timedelta(hours=2)

        fmt = "%Y-%m-%d %H:%M"

        self.booking_id = self.manager.create_booking(
            "M001", "V001",
            self.start.strftime(fmt),
            self.end.strftime(fmt)
        )

        self.assertIn(self.booking_id, self.manager.bookings)

        self.pricing = Mock()

        self.pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("8.00")
        }

        self.pricing.calcCancelFee.return_value = {
            "feeAmt": Decimal("0.00"),
            "feePct": 0
        }

        pricing_patch = patch.dict(
            "sys.modules", {"pricing": self.pricing}
        )

        pricing_patch.start()
        self.addCleanup(pricing_patch.stop)

    def check_rejected(self, booking_id, member_id, expected):
        original = deepcopy(self.manager.bookings)

        result = self.manager.cancel_booking(
            booking_id, member_id
        )

        self.assertEqual(result, expected)
        self.assertEqual(self.manager.bookings, original)

    # Booking ID conditions
    def test_non_string_booking_id(self):
        self.check_rejected(
            123, "M001", "Booking not found"
        )

    def test_unknown_booking_id(self):
        self.check_rejected(
            "B999", "M001", "Booking not found"
        )

    # Ownership condition
    def test_incorrect_owner(self):
        self.check_rejected(
            self.booking_id, "M002",
            "You cannot cancel this booking"
        )

    # Booking status condition
    def test_unconfirmed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "active"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    # Start time condition
    def test_booking_already_started(self):
        booking = self.manager.bookings[self.booking_id]

        booking["start_time"] = (
            datetime.now() - timedelta(hours=1)
        ).strftime("%Y-%m-%d %H:%M")

        self.check_rejected(
            self.booking_id, "M001",
            "Booking has already started"
        )

    # Pricing import condition
    def test_pricing_unavailable(self):
        with patch.dict("sys.modules", {"pricing": None}):
            self.check_rejected(
                self.booking_id, "M001",
                "Pricing is unavailable"
            )

    # Vehicle lookup condition
    def test_vehicle_not_found(self):
        del self.manager.vehicles["V001"]

        self.check_rejected(
            self.booking_id, "M001",
            "Vehicle not found"
        )

        self.pricing.calcTimeCharge.assert_not_called()

    # Existing price condition
    def test_price_already_exists(self):
        self.manager.bookings[self.booking_id]["price"] = (
            Decimal("12.00")
        )

        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        self.assertEqual(result, self.booking_id)
        self.pricing.calcTimeCharge.assert_not_called()
        self.pricing.calcCancelFee.assert_called_once()

    def test_price_requires_calculation(self):
        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        self.assertEqual(result, self.booking_id)
        self.pricing.calcTimeCharge.assert_called_once()
        self.pricing.calcCancelFee.assert_called_once()

    def test_zero_price_already_exists(self):
        self.manager.bookings[self.booking_id]["price"] = (
            Decimal("0.00")
        )

        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        self.assertEqual(result, self.booking_id)
        self.pricing.calcTimeCharge.assert_not_called()

    # Pricing exception conditions
    def test_time_charge_failure(self):
        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Invalid time charge"
        )

        self.check_rejected(
            self.booking_id, "M001",
            "Invalid time charge"
        )

        self.pricing.calcCancelFee.assert_not_called()

    def test_cancellation_fee_failure(self):
        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid cancellation fee"
        )

        self.check_rejected(
            self.booking_id, "M001",
            "Invalid cancellation fee"
        )

    # All conditions satisfied
    def test_successful_cancellation(self):
        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(result, self.booking_id)
        self.assertEqual(booking["status"], "cancelled")
        self.assertEqual(booking["price"], Decimal("8.00"))
        self.assertEqual(
            booking["cancellation_fee"], Decimal("0.00")
        )
        self.assertEqual(booking["cancellation_percentage"], 0)
        self.assertIn("cancelled_at", booking)
        self.assertEqual(len(self.manager.bookings), 1)


if __name__ == "__main__":
    unittest.main()