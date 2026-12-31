"""BK1 Boundary testing for booking start and end times."""

from datetime import datetime
from unittest.mock import patch

from weaj1.test.booking_checks import BookingChecks


class TestBoundary(BookingChecks):

    def test_before_start(self):
        self.reject("End time must be after start time",
                    end_time=self.at(-1))

    def test_equal_times(self):
        self.reject("End time must be after start time",
                    end_time=self.at(0))

    def test_one_minute(self):
        self.reject("Booking must last at least 30 minutes",
                    end_time=self.at(1))

    def test_start_before_now(self):
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.start
            self.reject("Booking cannot start in the past",
                        start_time=self.at(-1))

    def test_start_at_now(self):
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.start
            self.confirm(start_time=self.at(0))

    def test_start_after_now(self):
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.start
            self.confirm(start_time=self.at(1))