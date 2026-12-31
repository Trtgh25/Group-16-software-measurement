import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Category(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.start = datetime(2027, 1, 15, 12, 0)
        self.end = self.start + timedelta(hours=2)

        self.fmt = "%Y-%m-%d %H:%M"

        # Control the current time
        time_patch = patch("bookings.booking.datetime", wraps=datetime)
        self.mock_time = time_patch.start()
        self.addCleanup(time_patch.stop)

        self.mock_time.now.return_value = (
            self.start - timedelta(days=3)
        )

        self.booking_id = self.manager.create_booking(
            "M001", "V001",
            self.start.strftime(self.fmt),
            self.end.strftime(self.fmt)
        )

        self.assertIn(self.booking_id, self.manager.bookings)

        # Mock pricing functions
        self.pricing = Mock()

        self.pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("8.00")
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

    def check_valid(self, hours, existing_price, percentage):
        now = self.start - timedelta(hours=hours)
        self.mock_time.now.return_value = now

        if existing_price:
            self.manager.bookings[self.booking_id]["price"] = (
                Decimal("8.00")
            )

        fee = Decimal("8.00") * percentage / 100

        self.pricing.calcCancelFee.return_value = {
            "feeAmt": fee,
            "feePct": percentage
        }

        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(result, self.booking_id)
        self.assertEqual(booking["status"], "cancelled")
        self.assertEqual(booking["price"], Decimal("8.00"))
        self.assertEqual(booking["cancellation_fee"], fee)

        self.assertEqual(
            booking["cancellation_percentage"], percentage
        )

        self.assertEqual(
            datetime.fromisoformat(booking["cancelled_at"]), now        )

        self.assertEqual(len(self.manager.bookings), 1)

        self.pricing.calcCancelFee.assert_called_once_with(
            Decimal("8.00"), self.start, now
        )

        if existing_price:
            self.pricing.calcTimeCharge.assert_not_called()
        else:
            self.pricing.calcTimeCharge.assert_called_once_with(
                "economy", self.start, self.end
            )

    # Test Case 1
    def test_missing_booking_id(self):
        self.check_rejected(
            None, "M001", "Booking not found"
        )

    # Test Case 2
    def test_unknown_booking_id(self):
        self.check_rejected(
            "B999", "M001", "Booking not found"
        )

    # Test Case 3
    def test_incorrect_member(self):
        self.check_rejected(
            self.booking_id, "M002",
            "You cannot cancel this booking"
        )

    # Test Case 4
    def test_cancelled_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    # Test Case 5
    def test_completed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "completed"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    # Test Case 6
    def test_active_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "active"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    # Test Case 7
    def test_exactly_at_start(self):
        self.mock_time.now.return_value = self.start

        self.check_rejected(
            self.booking_id, "M001",
            "Booking has already started"
        )

    # Test Case 8
    def test_already_started(self):
        self.mock_time.now.return_value = (
            self.start + timedelta(minutes=30)
        )

        self.check_rejected(
            self.booking_id, "M001",
            "Booking has already started"
        )

    # Test Case 9
    def test_pricing_unavailable(self):
        with patch.dict("sys.modules", {"pricing": None}):
            self.check_rejected(
                self.booking_id, "M001",
                "Pricing is unavailable"
            )

    # Test Case 10
    def test_failed_calculation(self):
        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid cancellation charge"
        )

        self.check_rejected(
            self.booking_id, "M001",
            "Invalid cancellation charge"
        )

    # Test Case 11
    def test_early_existing_price(self):
        self.check_valid(48, True, 0)

    # Test Case 12
    def test_early_calculated_price(self):
        self.check_valid(48, False, 0)

    # Test Case 13
    def test_standard_existing_price(self):
        self.check_valid(12, True, 25)

    # Test Case 14
    def test_standard_calculated_price(self):
        self.check_valid(12, False, 25)

    # Test Case 15
    def test_late_existing_price(self):
        self.check_valid(1, True, 50)

    # Test Case 16
    def test_late_calculated_price(self):
        self.check_valid(1, False, 50)


if __name__ == "__main__":
    unittest.main()