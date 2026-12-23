from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch
from decimal import Decimal
from copy import deepcopy
from bookings.booking import BookingManager


class TestBK5Equivalence(TestCase):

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
            "timeCharge": Decimal("30.00")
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

    def modify(self, changes):
        return self.manager.modify_booking(
            self.booking_id, "M001", changes
        )

    def test_valid_modification(self):
        result = self.modify({"end_time": self.at(180)})
        self.assertEqual(result, self.booking_id)

        booking = self.manager.bookings[self.booking_id]
        self.assertEqual(booking["end_time"], self.at(180))

    def test_change_vehicle(self):
        self.modify({"vehicle_id": "V003"})
        booking = self.manager.bookings[self.booking_id]
        self.assertEqual(booking["vehicle_id"], "V003")

    def test_invalid_booking_id(self):
        result = self.manager.modify_booking(
            "B999", "M001", {"vehicle_id": "V003"}
        )
        self.assertEqual(result, "Booking not found")

    def test_wrong_member(self):
        result = self.manager.modify_booking(
            self.booking_id, "M002", {"vehicle_id": "V003"}
        )
        self.assertEqual(result, "You cannot modify this booking")

    def test_cancelled_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        result = self.modify({"vehicle_id": "V003"})
        self.assertEqual(
            result, "Only upcoming confirmed bookings can be modified"
        )

    def test_completed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "completed"

        result = self.modify({"vehicle_id": "V003"})
        self.assertEqual(
            result, "Only upcoming confirmed bookings can be modified"
        )

    def test_past_booking(self):
        self.manager.bookings[self.booking_id]["start_time"] = self.at(-4320)

        result = self.modify({"vehicle_id": "V003"})
        self.assertEqual(
            result, "Only upcoming confirmed bookings can be modified"
        )

    def test_unknown_vehicle(self):
        result = self.modify({"vehicle_id": "V999"})
        self.assertEqual(result, "Vehicle not found")

    def test_unavailable_vehicle(self):
        result = self.modify({"vehicle_id": "V002"})
        self.assertEqual(result, "Vehicle is unavailable")

    def test_invalid_changes(self):
        result = self.modify({"status": "completed"})
        self.assertEqual(result, "Invalid booking changes")

    def test_empty_changes(self):
        result = self.modify({})
        self.assertEqual(result, "Invalid booking changes")

    def test_booking_clash(self):
        self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )

        result = self.modify({"end_time": self.at(240)})
        self.assertEqual(result, "Vehicle is already booked for this period")

    def test_price_recalculation(self):
        self.modify({
            "vehicle_id": "V003",
            "end_time": self.at(180)
        })

        booking = self.manager.bookings[self.booking_id]

        self.assertEqual(booking["price"], Decimal("30.00"))
        self.pricing.calcTimeCharge.assert_called_once_with(
            "premium", self.start, self.start + timedelta(hours=3)
        )

    def test_original_booking_unchanged(self):
        original = deepcopy(self.manager.bookings)

        self.modify({"vehicle_id": "V002"})

        self.assertEqual(self.manager.bookings, original)

    def test_booking_id_unchanged(self):
        result = self.modify({"vehicle_id": "V003"})

        self.assertEqual(result, self.booking_id)
        self.assertEqual(len(self.manager.bookings), 1)