"""BK5 manual concolic testing for booking modifications."""

from copy import deepcopy
from datetime import datetime
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK5Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        clock.now.return_value = datetime(2027, 1, 1, 10)

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {"timeCharge": 20}

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

        first = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "start_time": "2027-01-02 10:00",
            "end_time": "2027-01-02 11:00",
            "price": 10
        }

        second = dict(first, start_time="2027-01-02 12:00",
                      end_time="2027-01-02 13:00")

        self.manager.bookings = {"B1": first, "B2": second}
        self.seed = {"end_time": second["start_time"]}

    def test_seed(self):
        # C01: B1 ends exactly when B2 starts
        expected = deepcopy(self.manager.bookings)
        expected["B1"].update(self.seed, price=20)

        result = self.manager.modify_booking("B1", "M001", self.seed)

        self.assertEqual(result, "B1")
        self.assertEqual(self.manager.bookings, expected)

        self.pricing.calcTimeCharge.assert_called_once_with(
            "economy",
            datetime(2027, 1, 2, 10),
            datetime(2027, 1, 2, 12)
        )

    def test_input_flips(self):
        cases = [
            ("C02", "B1", "M001", {"end_time": "2027-01-02 12:01"},
             "Vehicle is already booked for this period"),

            ("C03", "B1", "M001", {"end_time": "2027-01-02 10:29"},
             "Booking must last at least 30 minutes"),

            ("C04", "B1", "M001", dict(self.seed, vehicle_id="V002"),
             "Vehicle is unavailable"),

            ("C05", "B1", "M001", dict(self.seed, price=0),
             "Invalid booking changes"),

            ("C06", "B1", "M002", self.seed,
             "You cannot modify this booking"),

            ("C07", "B9", "M001", self.seed,
             "Booking not found")
        ]

        before = deepcopy(self.manager.bookings)

        for case, bid, member, changes, error in cases:
            with self.subTest(case=case):
                result = self.manager.modify_booking(
                    bid, member, changes
                )

                self.assertEqual(result, error)
                self.assertEqual(self.manager.bookings, before)
                self.pricing.calcTimeCharge.assert_not_called()

    def test_pricing_failure(self):
        # C08: Keep the seed valid but make the quote fail
        before = deepcopy(self.manager.bookings)

        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Invalid rate"
        )

        result = self.manager.modify_booking("B1", "M001", self.seed)

        self.assertEqual(result, "Invalid rate")
        self.assertEqual(self.manager.bookings, before)