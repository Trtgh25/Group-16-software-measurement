"""BK6 manual concolic testing for booking cancellations."""

from copy import deepcopy
from datetime import datetime
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Concolic(TestCase):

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
        self.start = datetime(2027, 1, 10, 12)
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

    def cancel(self):
        return self.manager.cancel_booking("B1", "M001")

    def test_seed(self):
        # C01: confirmed booking with a stored price
        self.assertEqual(self.cancel(), "B1")

        saved = self.manager.bookings["B1"]

        self.assertEqual(saved["status"], "cancelled")
        self.assertEqual(saved["cancellation_fee"], 4)
        self.assertEqual(
            datetime.fromisoformat(saved["cancelled_at"]), self.now
        )

        self.pricing.calcTimeCharge.assert_not_called()
        self.pricing.calcCancelFee.assert_called_once_with(
            8, self.start, self.now
        )

    def test_at_start(self):
        # C02: move the clock to the exact start time
        self.clock.now.return_value = self.start
        before = deepcopy(self.manager.bookings)

        self.assertEqual(self.cancel(), "Booking has already started")
        self.assertEqual(self.manager.bookings, before)
        self.pricing.calcCancelFee.assert_not_called()

    def test_missing_price(self):
        # C03: remove the stored price
        self.booking.pop("price")

        self.assertEqual(self.cancel(), "B1")

        self.pricing.calcTimeCharge.assert_called_once_with(
            "economy", self.start, datetime(2027, 1, 10, 14)
        )

        saved = self.manager.bookings["B1"]

        self.assertEqual(saved["price"], 8)
        self.assertEqual(saved["status"], "cancelled")
        self.assertEqual(saved["cancellation_fee"], 4)

    def test_fee_failure_after_quote(self):
        # C04: repeat C03 but make the second calculation fail
        self.booking.pop("price")

        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid fee"
        )

        before = deepcopy(self.manager.bookings)

        self.assertEqual(self.cancel(), "Invalid fee")

        self.pricing.calcTimeCharge.assert_called_once_with(
            "economy", self.start, datetime(2027, 1, 10, 14)
        )

        self.pricing.calcCancelFee.assert_called_once_with(
            8, self.start, self.now
        )

        self.assertEqual(self.manager.bookings, before)