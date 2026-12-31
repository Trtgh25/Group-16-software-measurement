"""BK8 concolic testing for vehicle collection and no shows."""

from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK8Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.booking = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "price": 8,
            "start_time": "2027-01-10 10:00",
            "end_time": "2027-01-10 12:00"
        }

        self.manager.bookings["B1"] = self.booking
        self.start = datetime(2027, 1, 10, 10)
        self.limit = self.start + timedelta(minutes=30)

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {"timeCharge": 8}
        self.pricing.calcCancelFee.return_value = {"feeAmt": 8}

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

    def collect(self, seconds=0):
        self.clock.now.return_value = self.limit + timedelta(
            seconds=seconds
        )

        return self.manager.process_collection("B1", "M001")

    def test_seed(self):
        # C01: collection exactly 30 minutes after start
        self.assertEqual(self.collect(), "B1")
        self.assertEqual(self.booking["status"], "active")
        self.pricing.calcCancelFee.assert_not_called()

    def test_one_second_late(self):
        # C02: cross the collection limit by one second
        self.assertEqual(self.collect(1), "No show recorded")

        self.assertEqual(self.booking["status"], "no_show")
        self.assertEqual(self.booking["billing_status"], "calculated")
        self.assertEqual(self.booking["no_show_fee"], 8)

        self.pricing.calcCancelFee.assert_called_once_with(
            8, self.start, self.limit + timedelta(seconds=1),
            noShow=True
        )

    def test_booking_ends_at_limit(self):
        # C03: keep the seed time but shorten the booking
        self.booking["end_time"] = "2027-01-10 10:30"

        self.assertEqual(self.collect(), "No show recorded")
        self.assertEqual(self.booking["status"], "no_show")

    def check_fee_failure(self):
        self.pricing.calcCancelFee.side_effect = ValueError(
            "Invalid fee"
        )

        self.assertEqual(self.collect(1), "No show recorded")

        self.pricing.calcCancelFee.assert_called_once_with(
            8, self.start, self.limit + timedelta(seconds=1),
            noShow=True
        )

        self.assertEqual(self.booking["status"], "no_show")
        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(self.booking["billing_error"], "Invalid fee")
        self.assertNotIn("no_show_fee", self.booking)

    def test_stored_price_failure(self):
        # C04: fee calculation fails with a stored price
        self.check_fee_failure()
        self.pricing.calcTimeCharge.assert_not_called()

    def test_calculated_price_failure(self):
        # C05: original price calculated but fee calculation fails
        self.booking.pop("price")

        self.check_fee_failure()

        self.pricing.calcTimeCharge.assert_called_once_with(
            "economy", self.start, datetime(2027, 1, 10, 12)
        )