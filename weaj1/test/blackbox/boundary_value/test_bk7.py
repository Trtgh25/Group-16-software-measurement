import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK7Boundary(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 10, 10, 0)

        clock = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

        self.clock.now.return_value = self.now

    def at(self, minutes):
        return (self.now + timedelta(minutes=minutes)).strftime(
            "%Y-%m-%d %H:%M"
        )

    def check_request(self, start, duration, error=None, vehicle="V002"):
        result = self.manager.manage_waiting_list(
            "M001", vehicle, self.at(start), self.at(start + duration)
        )

        if error is not None:
            self.assertEqual(result, error)
            self.assertEqual(self.manager.waiting_list, [])

        else:
            self.assertEqual(len(self.manager.waiting_list), 1)
            self.assertEqual(
                self.manager.waiting_list[0]["request_id"], result
            )

    # Minimum duration boundary
    def test_minimum_duration(self):
        for minutes in (29, 30, 31):
            with self.subTest(minutes=minutes):
                self.manager = BookingManager()

                error = (
                    "Booking must last at least 30 minutes"
                    if minutes == 29 else None
                )

                self.check_request(60, minutes, error)

    # Maximum duration boundary
    def test_maximum_duration(self):
        for minutes in (10079, 10080, 10081):
            with self.subTest(minutes=minutes):
                self.manager = BookingManager()

                error = (
                    "Booking cannot exceed 7 days"
                    if minutes == 10081 else None
                )

                self.check_request(60, minutes, error)

    # Advance booking boundary
    def test_advance_limit(self):
        for minutes in (43199, 43200, 43201):
            with self.subTest(minutes=minutes):
                self.manager = BookingManager()

                error = (
                    "Booking cannot start more than 30 days in advance"
                    if minutes == 43201 else None
                )

                self.check_request(minutes, 60, error)

    # Existing booking overlap boundary
    def test_booking_overlap(self):
        for start in (179, 180, 181):
            with self.subTest(start=start):
                self.manager = BookingManager()

                booking = self.manager.create_booking(
                    "M001", "V001", self.at(60), self.at(180)
                )

                self.assertIn(booking, self.manager.bookings)

                error = (
                    None if start == 179
                    else "Vehicle is available for this period"
                )

                self.check_request(start, 60, error, "V001")

    # Waiting list expiry boundary
    def test_expiry(self):
        for minutes in (59, 60, 61):
            with self.subTest(minutes=minutes):
                self.manager = BookingManager()
                self.clock.now.return_value = self.now

                self.check_request(60, 60)

                self.clock.now.return_value = (
                    self.now + timedelta(minutes=minutes)
                )

                self.manager.remove_expired_requests()

                self.assertEqual(
                    len(self.manager.waiting_list),
                    1 if minutes == 59 else 0
                )