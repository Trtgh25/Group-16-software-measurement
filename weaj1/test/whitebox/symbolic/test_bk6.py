"""BK6 manual symbolic paths for booking cancellation."""

from copy import deepcopy
from datetime import datetime
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.booking = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "price": 8,
            "start_time": "2027-01-10 12:00",
            "end_time": "2027-01-10 14:00"
        }

        self.manager.bookings["B1"] = self.booking
        self.now = datetime(2027, 1, 10, 10, 0, 30)

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        self.clock.now.return_value = self.now

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {"timeCharge": 8}
        self.pricing.calcCancelFee.return_value = {
            "feeAmt": 4, "feePct": 50
        }

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

    def reject(self, error, bid="B1", member="M001"):
        before = deepcopy(self.manager.bookings)

        result = self.manager.cancel_booking(bid, member)

        self.assertEqual(result, error)
        self.assertEqual(self.manager.bookings, before)

    def test_access(self):
        # P1 to P3: invalid ID, unknown ID and wrong owner
        self.reject("Booking not found", bid=None)
        self.reject("Booking not found", bid="B9")
        self.reject("You cannot cancel this booking", member="M002")

    def test_status_and_time(self):
        # P4: booking already cancelled
        with patch.dict(self.booking, status="cancelled"):
            self.reject("Only confirmed bookings can be cancelled")

        # P5: cancellation at the booking start time
        self.clock.now.return_value = datetime(2027, 1, 10, 12)
        self.reject("Booking has already started")

    def test_missing_dependencies(self):
        # P6: pricing unavailable
        with patch.dict("sys.modules", {"pricing": None}):
            self.reject("Pricing is unavailable")

        # P7: missing price and unknown vehicle
        self.booking.pop("price")
        self.booking["vehicle_id"] = "V999"
        self.reject("Vehicle not found")

    def test_pricing_errors(self):
        # P8: original price calculation fails
        with patch.dict(self.booking, price=None):
            self.pricing.calcTimeCharge.side_effect = ValueError(
                "Invalid rate"
            )
            self.reject("Invalid rate")
            self.pricing.calcCancelFee.assert_not_called()

        # P9: cancellation fee calculation fails
        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid fee"
        )
        self.reject("Invalid fee")

    def test_success(self):
        # P10: stored price, P11: calculated price
        for path, stored in [("P10", True), ("P11", False)]:
            with self.subTest(path=path):
                self.pricing.reset_mock()
                original = self.booking.copy()

                if not stored:
                    original.pop("price")

                self.manager.bookings["B1"] = original

                expected = dict(
                    original,
                    status="cancelled",
                    price=8,
                    cancelled_at="2027-01-10 10:00:30",
                    cancellation_fee=4,
                    cancellation_percentage=50
                )

                result = self.manager.cancel_booking("B1", "M001")

                self.assertEqual(result, "B1")
                self.assertEqual(self.manager.bookings["B1"], expected)

                start = datetime(2027, 1, 10, 12)

                self.pricing.calcCancelFee.assert_called_once_with(
                    8, start, self.now
                )

                if stored:
                    self.pricing.calcTimeCharge.assert_not_called()
                else:
                    self.pricing.calcTimeCharge.assert_called_once_with(
                        "economy", start, datetime(2027, 1, 10, 14)
                    )