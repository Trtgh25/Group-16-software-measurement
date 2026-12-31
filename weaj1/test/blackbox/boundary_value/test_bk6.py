import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from bookings.booking import BookingManager

try:
    from pricing import calcCancelFee, calcTimeCharge
except ImportError:
    calcCancelFee = None


class TestBK6Boundary(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 10, 10, 0)

    def check_boundary(self, minutes, expected_percentage):
        start = self.now + timedelta(minutes=minutes)
        end = start + timedelta(hours=2)

        fmt = "%Y-%m-%d %H:%M"

        with patch("bookings.booking.datetime",
                   wraps=datetime) as mock_time:

            # Create booking before its start time
            mock_time.now.return_value = self.now - timedelta(days=2)

            booking_id = self.manager.create_booking(
                "M001", "V001",
                start.strftime(fmt),
                end.strftime(fmt)
            )

            self.assertIn(booking_id, self.manager.bookings)

            original = self.manager.bookings[booking_id].copy()

            # Set cancellation time
            mock_time.now.return_value = self.now

            if expected_percentage is not None and calcCancelFee is None:
                self.skipTest("PB5 pricing module unavailable")

            result = self.manager.cancel_booking(
                booking_id, "M001"
            )

            booking = self.manager.bookings[booking_id]

            if expected_percentage is None:
                self.assertEqual(
                    result, "Booking has already started"
                )
                self.assertEqual(booking, original)

            else:
                self.assertEqual(result, booking_id)
                self.assertEqual(booking["status"], "cancelled")

                self.assertEqual(
                    booking["cancellation_percentage"],
                    expected_percentage
                )

                expected_fee = (
                    Decimal("8.00") * expected_percentage / 100
                )

                self.assertEqual(
                    booking["cancellation_fee"], expected_fee
                )

    # Booking start boundary
    def test_one_minute_after_start(self):
        self.check_boundary(-1, None)

    def test_exact_start_time(self):
        self.check_boundary(0, None)

    def test_one_minute_before_start(self):
        self.check_boundary(1, 50)

    # Two hour boundary
    def test_below_two_hours(self):
        self.check_boundary(119, 50)

    def test_exactly_two_hours(self):
        self.check_boundary(120, 25)

    def test_above_two_hours(self):
        self.check_boundary(121, 25)

    # Twenty four hour boundary
    def test_below_twenty_four_hours(self):
        self.check_boundary(1439, 25)

    def test_exactly_twenty_four_hours(self):
        self.check_boundary(1440, 0)

    def test_above_twenty_four_hours(self):
        self.check_boundary(1441, 0)

    def test_cancellation_preserves_seconds(self):
        now = self.now.replace(second=30)
        start = self.now + timedelta(hours=2)

        self.manager.bookings["B1"] = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "price": Decimal("8.00"),
            "start_time": "2027-01-10 12:00",
            "end_time": "2027-01-10 14:00"
        }

        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = now

            self.assertEqual(
                self.manager.cancel_booking("B1", "M001"), "B1"
            )

        booking = self.manager.bookings["B1"]
        saved = datetime.fromisoformat(booking["cancelled_at"])

        self.assertEqual(saved, now)
        self.assertEqual(booking["cancellation_percentage"], 50)

        recalculated = calcCancelFee(booking["price"], start, saved)

        self.assertEqual(
            recalculated["feeAmt"], booking["cancellation_fee"]
        )

if __name__ == "__main__":
    unittest.main()