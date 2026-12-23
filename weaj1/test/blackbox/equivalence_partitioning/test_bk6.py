import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Equivalence(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()

        start = datetime.now() + timedelta(days=3)
        end = start + timedelta(hours=2)

        self.start = start.strftime("%Y-%m-%d %H:%M")
        self.end = end.strftime("%Y-%m-%d %H:%M")

        self.booking_id = self.manager.create_booking(
            "M001", "V001", self.start, self.end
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

    # Valid cancellation
    def test_valid_cancellation(self):
        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        self.assertEqual(result, self.booking_id)

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(booking["status"], "cancelled")
        self.assertIn("cancelled_at", booking)

    # Invalid booking IDs
    def test_missing_booking_id(self):
        self.check_rejected(None, "M001", "Booking not found")

    def test_empty_booking_id(self):
        self.check_rejected("", "M001", "Booking not found")

    def test_unknown_booking_id(self):
        self.check_rejected("B999", "M001", "Booking not found")

    # Invalid ownership
    def test_incorrect_member(self):
        self.check_rejected(
            self.booking_id, "M002",
            "You cannot cancel this booking"
        )

    def test_missing_member(self):
        self.check_rejected(
            self.booking_id, None,
            "You cannot cancel this booking"
        )

    # Invalid booking statuses
    def test_cancelled_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    def test_completed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "completed"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    def test_active_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "active"

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )

    # Booking already started
    def test_started_booking(self):
        booking = self.manager.bookings[self.booking_id]

        booking["start_time"] = (
            datetime.now() - timedelta(hours=1)
        ).strftime("%Y-%m-%d %H:%M")

        self.check_rejected(
            self.booking_id, "M001",
            "Booking has already started"
        )

    # Cancellation with existing price
    def test_existing_price(self):
        booking = self.manager.bookings[self.booking_id]
        booking["price"] = Decimal("12.00")

        result = self.manager.cancel_booking(
            self.booking_id, "M001"
        )

        self.assertEqual(result, self.booking_id)

        updated = self.manager.bookings[self.booking_id]

        self.assertEqual(updated["price"], Decimal("12.00"))
        self.pricing.calcTimeCharge.assert_not_called()

    # Pricing failure
    def test_pricing_failure(self):
        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid cancellation charge"
        )

        self.check_rejected(
            self.booking_id, "M001",
            "Invalid cancellation charge"
        )

    # Vehicle released after cancellation
    def test_vehicle_released(self):
        self.manager.cancel_booking(self.booking_id, "M001")

        new_booking = self.manager.create_booking(
            "M001", "V001", self.start, self.end
        )

        self.assertIn(new_booking, self.manager.bookings)
        self.assertNotEqual(new_booking, self.booking_id)
        self.assertEqual(len(self.manager.bookings), 2)

    # Booking history retained
    def test_booking_history_retained(self):
        self.manager.cancel_booking(self.booking_id, "M001")

        self.assertIn(self.booking_id, self.manager.bookings)
        self.assertEqual(len(self.manager.bookings), 1)

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(booking["status"], "cancelled")

    # Repeated cancellation
    def test_double_cancellation(self):
        self.manager.cancel_booking(self.booking_id, "M001")

        self.check_rejected(
            self.booking_id, "M001",
            "Only confirmed bookings can be cancelled"
        )