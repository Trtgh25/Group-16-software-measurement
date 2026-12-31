import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK8Boundary(unittest.TestCase):

    def collect(self, seconds, duration=120, mileage=15000):
        manager = BookingManager()
        manager.vehicles["V001"]["mileage"] = mileage

        start = datetime(2027, 1, 10, 10)
        end = start + timedelta(minutes=duration)
        fmt = "%Y-%m-%d %H:%M"

        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = start - timedelta(days=1)

            key = manager.create_booking(
                "M001", "V001", start.strftime(fmt), end.strftime(fmt)
            )

            self.assertIn(key, manager.bookings)

            clock.now.return_value = start + timedelta(seconds=seconds)

            with patch.dict("sys.modules", {"pricing": None}):
                result = manager.process_collection(key, "M001")

        return result, manager.bookings[key]

    # Collection time boundaries
    def test_collection_window(self):
        cases = [
            (-1, "confirmed"),
            (0, "active"),
            (1, "active"),
            (1799, "active"),
            (1800, "active"),
            (1801, "no_show")
        ]

        for seconds, expected in cases:
            with self.subTest(seconds=seconds):
                result, booking = self.collect(seconds)

                self.assertEqual(booking["status"], expected)

                if seconds < 0:
                    self.assertEqual(
                        result, "Too early to collect vehicle"
                    )

    # Booking end boundary
    def test_short_booking_end(self):
        cases = [
            (1799, "active"),
            (1800, "no_show"),
            (1801, "no_show")
        ]

        for seconds, expected in cases:
            with self.subTest(seconds=seconds):
                _, booking = self.collect(seconds, duration=30)

                self.assertEqual(booking["status"], expected)

    # Starting mileage boundary
    def test_starting_mileage(self):
        for miles in (-1, 0, 1):
            with self.subTest(miles=miles):
                result, booking = self.collect(60, mileage=miles)

                if miles < 0:
                    self.assertEqual(result, "Invalid starting mileage")
                    self.assertEqual(booking["status"], "confirmed")

                else:
                    self.assertEqual(booking["status"], "active")
                    self.assertEqual(booking["start_mileage"], miles)