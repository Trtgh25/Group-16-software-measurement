from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch
from decimal import Decimal
from copy import deepcopy
from bookings.booking import BookingManager


class TestBK5Category(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.start = (datetime.now() + timedelta(days=2)).replace(
            second=0, microsecond=0
        )

        self.booking_id = self.manager.create_booking(
            "M001", "V001", self.at(0), self.at(120)
        )

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("20.00")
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

    # Check rejected modifications
    def reject(self, changes, message, member="M001", booking_id=None):
        original = deepcopy(self.manager.bookings)

        if booking_id is None:
            booking_id = self.booking_id

        result = self.manager.modify_booking(
            booking_id, member, changes
        )

        self.assertEqual(result, message)
        self.assertEqual(self.manager.bookings, original)

    # Check successful modifications
    def confirm(self, vehicle, start, end):
        changes = {
            "vehicle_id": vehicle,
            "start_time": self.at(start),
            "end_time": self.at(end)
        }

        result = self.manager.modify_booking(
            self.booking_id, "M001", changes
        )

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(result, self.booking_id)
        self.assertEqual(booking["booking_id"], self.booking_id)
        self.assertEqual(booking["vehicle_id"], vehicle)
        self.assertEqual(booking["start_time"], self.at(start))
        self.assertEqual(booking["end_time"], self.at(end))
        self.assertEqual(booking["price"], Decimal("20.00"))
        self.assertEqual(len(self.manager.bookings), 1)

    # Test Case 1
    def test_missing_booking_id(self):
        self.reject({"vehicle_id": "V003"},
                    "Booking not found", booking_id="")

    # Test Case 2
    def test_unknown_booking_id(self):
        self.reject({"vehicle_id": "V003"},
                    "Booking not found", booking_id="B999")

    # Test Case 3
    def test_incorrect_member(self):
        self.reject({"vehicle_id": "V003"},
                    "You cannot modify this booking", member="M002")

    # Test Case 4
    def test_cancelled_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        self.reject({"vehicle_id": "V003"},
                    "Only upcoming confirmed bookings can be modified")

    # Test Case 5
    def test_completed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "completed"

        self.reject({"vehicle_id": "V003"},
                    "Only upcoming confirmed bookings can be modified")

    # Test Case 6
    def test_already_started(self):
        self.manager.bookings[self.booking_id]["start_time"] = self.at(-2900)

        self.reject({"vehicle_id": "V003"},
                    "Only upcoming confirmed bookings can be modified")

    # Test Case 7
    def test_empty_changes(self):
        self.reject({}, "Invalid booking changes")

    # Test Case 8
    def test_unsupported_changes(self):
        self.reject({"status": "completed"},
                    "Invalid booking changes")

    # Test Case 9
    def test_unavailable_vehicle(self):
        self.reject({"vehicle_id": "V002"},
                    "Vehicle is unavailable")

    # Test Case 10
    def test_unknown_vehicle(self):
        self.reject({"vehicle_id": "V999"},
                    "Vehicle not found")

    # Test Case 11
    def test_below_minimum(self):
        self.reject({"end_time": self.at(15)},
                    "Booking must last at least 30 minutes")

    # Test Case 12
    def test_above_maximum(self):
        self.reject({"end_time": self.at(11000)},
                    "Booking cannot exceed 7 days")

    # Test Case 13
    def test_invalid_date_format(self):
        self.reject({"start_time": "invalid"},
                    "Invalid date or time format")

    # Test Case 14
    def test_overlapping_booking(self):
        self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )

        self.reject({"end_time": self.at(240)},
                    "Vehicle is already booked for this period")

    # Test Case 15
    def test_failed_pricing(self):
        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Pricing calculation failed"
        )

        self.reject({"vehicle_id": "V003"},
                    "Pricing calculation failed")

    # Test Case 16
    def test_original_vehicle_extended(self):
        self.confirm("V001", 0, 180)

    # Test Case 17
    def test_original_vehicle_reduced(self):
        self.confirm("V001", 0, 60)

    # Test Case 18
    def test_original_vehicle_new_date(self):
        self.confirm("V001", 1440, 1560)

    # Test Case 19
    def test_different_vehicle_extended(self):
        self.confirm("V003", 0, 180)

    # Test Case 20
    def test_different_vehicle_reduced(self):
        self.confirm("V003", 0, 60)

    # Test Case 21
    def test_different_vehicle_new_date(self):
        self.confirm("V003", 1440, 1560)