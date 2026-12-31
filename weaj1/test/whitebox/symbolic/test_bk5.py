"""BK5 manual symbolic paths for modifying a booking."""

from copy import deepcopy
from datetime import datetime
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK5Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.booking = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "price": 10,
            "start_time": "2027-01-02 10:00",
            "end_time": "2027-01-02 11:00"
        }

        self.manager.bookings["B1"] = self.booking
        self.change = {"end_time": "2027-01-02 12:00"}

        clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        clock.now.return_value = datetime(2027, 1, 1, 10)

    def reject(self, changes, expected, bid="B1", member="M001"):
        before = deepcopy(self.manager.bookings)

        result = self.manager.modify_booking(bid, member, changes)

        self.assertEqual(result, expected)
        self.assertEqual(self.manager.bookings, before)

    def test_booking_access(self):
        # P1 to P3: invalid ID, unknown ID and wrong owner
        self.reject(self.change, "Booking not found", bid=None)
        self.reject(self.change, "Booking not found", bid="B9")
        self.reject(self.change, "You cannot modify this booking",
                    member="M002")

        error = "Only upcoming confirmed bookings can be modified"

        # P4: booking is cancelled
        with patch.dict(self.booking, status="cancelled"):
            self.reject(self.change, error)

        # P5: booking has already started
        with patch.dict(self.booking, start_time="2027-01-01 10:00"):
            self.reject(self.change, error)

    def test_changes(self):
        cases = [
            ("P6", None),
            ("P7", {}),
            ("P8", {"price": 0})
        ]

        for path, change in cases:
            with self.subTest(path=path):
                self.reject(change, "Invalid booking changes")

        # P9: invalid booking window
        self.reject({"end_time": self.booking["start_time"]},
                    "End time must be after start time")

    def test_vehicle(self):
        # P10 to P12: invalid, unknown and unavailable vehicles
        self.reject({"vehicle_id": None}, "Vehicle not found")
        self.reject({"vehicle_id": "V999"}, "Vehicle not found")
        self.reject({"vehicle_id": "V002"}, "Vehicle is unavailable")

        # P13: another booking clashes
        self.manager.bookings["B2"] = dict(
            self.booking, vehicle_id="V003"
        )

        self.reject({"vehicle_id": "V003"},
                    "Vehicle is already booked for this period")

    def test_pricing_errors(self):
        # P14: pricing module unavailable
        with patch.dict("sys.modules", {"pricing": None}):
            self.reject(self.change, "Pricing is unavailable")

        # P15: pricing calculation fails
        pricing = Mock()
        pricing.calcTimeCharge.side_effect = ValueError("Invalid rate")

        with patch.dict("sys.modules", {"pricing": pricing}):
            self.reject(self.change, "Invalid rate")

    def test_success(self):
        # P16: successful modification and price recalculation
        pricing = Mock()
        pricing.calcTimeCharge.return_value = {"timeCharge": 20}

        expected = {**self.booking, **self.change, "price": 20}

        with patch.dict("sys.modules", {"pricing": pricing}):
            result = self.manager.modify_booking(
                "B1", "M001", self.change
            )

        pricing.calcTimeCharge.assert_called_once_with(
            "economy",
            datetime(2027, 1, 2, 10),
            datetime(2027, 1, 2, 12)
        )

        self.assertEqual(result, "B1")
        self.assertEqual(self.manager.bookings, {"B1": expected})