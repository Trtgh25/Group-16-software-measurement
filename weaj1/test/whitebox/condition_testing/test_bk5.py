import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK5Condition(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.start = datetime.now() + timedelta(days=2)

        self.booking_id = self.manager.create_booking(
            "M001", "V001", self.at(0), self.at(120)
        )

        self.assertIn(self.booking_id, self.manager.bookings)

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("12.00")
        }

        pricing_patch = patch.dict(
            "sys.modules", {"pricing": self.pricing}
        )
        pricing_patch.start()
        self.addCleanup(pricing_patch.stop)

    def at(self, minutes):
        return (self.start + timedelta(minutes=minutes)).strftime(
            "%Y-%m-%d %H:%M"
        )

    def check_rejected(self, booking_id, member_id, changes, expected):
        original = deepcopy(self.manager.bookings)

        result = self.manager.modify_booking(
            booking_id, member_id, changes
        )

        self.assertEqual(result, expected)
        self.assertEqual(self.manager.bookings, original)
        self.pricing.calcTimeCharge.assert_not_called()

    # Booking ID conditions
    def test_non_string_booking_id(self):
        self.check_rejected(
            123, "M001", {"end_time": self.at(180)},
            "Booking not found"
        )

    def test_unknown_booking_id(self):
        self.check_rejected(
            "B999", "M001", {"end_time": self.at(180)},
            "Booking not found"
        )

    # Ownership condition
    def test_incorrect_member(self):
        self.check_rejected(
            self.booking_id, "M002", {"end_time": self.at(180)},
            "You cannot modify this booking"
        )

    # Booking status and start time conditions
    def test_cancelled_future_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        self.check_rejected(
            self.booking_id, "M001", {"end_time": self.at(180)},
            "Only upcoming confirmed bookings can be modified"
        )

    def test_confirmed_booking_already_started(self):
        booking = self.manager.bookings[self.booking_id]
        booking["start_time"] = (
            datetime.now() - timedelta(hours=1)
        ).strftime("%Y-%m-%d %H:%M")

        self.check_rejected(
            self.booking_id, "M001", {"end_time": self.at(180)},
            "Only upcoming confirmed bookings can be modified"
        )

    # Booking changes conditions
    def test_changes_not_dictionary(self):
        self.check_rejected(
            self.booking_id, "M001", [],
            "Invalid booking changes"
        )

    def test_empty_dictionary(self):
        self.check_rejected(
            self.booking_id, "M001", {},
            "Invalid booking changes"
        )

    def test_unsupported_field(self):
        self.check_rejected(
            self.booking_id, "M001",
            {"end_time": self.at(180), "price": 5},
            "Invalid booking changes"
        )

    # Vehicle conditions
    def test_non_string_vehicle_id(self):
        self.check_rejected(
            self.booking_id, "M001", {"vehicle_id": 123},
            "Vehicle not found"
        )

    def test_unknown_vehicle(self):
        self.check_rejected(
            self.booking_id, "M001", {"vehicle_id": "V999"},
            "Vehicle not found"
        )

    def test_unavailable_vehicle(self):
        self.check_rejected(
            self.booking_id, "M001", {"vehicle_id": "V002"},
            "Vehicle is unavailable"
        )

    # Booking clash condition
    def test_clash_with_another_booking(self):
        other_id = self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )

        self.assertIn(other_id, self.manager.bookings)

        self.check_rejected(
            self.booking_id, "M001", {"end_time": self.at(240)},
            "Vehicle is already booked for this period"
        )

    # Pricing conditions
    def test_pricing_unavailable(self):
        with patch.dict("sys.modules", {"pricing": None}):
            self.check_rejected(
                self.booking_id, "M001", {"end_time": self.at(180)},
                "Pricing is unavailable"
            )

    def test_pricing_calculation_failure(self):
        original = deepcopy(self.manager.bookings)

        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Invalid pricing"
        )

        result = self.manager.modify_booking(
            self.booking_id, "M001", {"end_time": self.at(180)}
        )

        self.assertEqual(result, "Invalid pricing")
        self.assertEqual(self.manager.bookings, original)

    # All validation conditions satisfied
    def test_successful_modification(self):
        result = self.manager.modify_booking(
            self.booking_id, "M001", {"end_time": self.at(180)}
        )

        self.assertEqual(result, self.booking_id)

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(booking["end_time"], self.at(180))
        self.assertEqual(booking["price"], Decimal("12.00"))
        self.assertEqual(len(self.manager.bookings), 1)
        self.pricing.calcTimeCharge.assert_called_once()


if __name__ == "__main__":
    unittest.main()