from unittest.mock import patch

"""BK2 cases derived manually from a valid booking window."""
from datetime import datetime, timedelta
from unittest import TestCase

from bookings.booking import BookingManager


class TestBK2Concolic(TestCase):

    def setUp(self):
        self.now = datetime(2027, 1, 1, 10)
        self.validate = BookingManager().validate_booking_window

    def test_seed_and_time_flips(self):
        # S = now + delay, E = S + duration
        # Both offsets are in minutes
        day = 1440

        cases = [
            ("C01", day, 60, None),
            ("C02", 30 * day + 1, 60,
             "Booking cannot start more than 30 days in advance"),
            ("C03", day, 7 * day + 1,
             "Booking cannot exceed 7 days"),
            ("C04", day, 29,
             "Booking must last at least 30 minutes"),
            ("C05", day, 0,
             "End time must be after start time"),
            ("C06", -1, 60,
             "Booking cannot start in the past"),
            ("C07", 30 * day, 30, None),
            ("C08", 0, 7 * day, None),
        ]

        for case, delay, duration, error in cases:
            with self.subTest(case=case):
                start = self.now + timedelta(minutes=delay)
                end = start + timedelta(minutes=duration)

                result = self.validate(
                    start.strftime("%Y-%m-%d %H:%M"),
                    end.strftime("%Y-%m-%d %H:%M"),
                    now=self.now
                )

                self.assertEqual(
                    result, (error is None, error or "Valid booking period")
                )

    def test_input_flips(self):
        start = "2027-01-02 10:00"
        end = "2027-01-02 11:00"
        invalid = "Invalid date or time format"
        missing = "Booking dates and times are required"

        # Reverse exact formatting, successful parsing, then presence
        cases = [
            ("C09", start, "2027-01-2 11:00", invalid),
            ("C10", "2027-1-02 10:00", end, invalid),
            ("C11", start, "bad", invalid),
            ("C12", "bad", end, invalid),
            ("C13", start, "", missing),
            ("C14", "", end, missing),
        ]

        for case, s, e, error in cases:
            with self.subTest(case=case):
                self.assertEqual(
                    self.validate(s, e, now=self.now),
                    (False, error)
                )

    def test_default_clock(self):
        # C15: negate the assumption that now is supplied
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.now

            result = self.validate(
                "2027-01-01 09:59", "2027-01-01 11:00"
            )

            clock.now.assert_called_once_with()
            self.assertEqual(
                result, (False, "Booking cannot start in the past")
            )